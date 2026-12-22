"""Bänder und Gradient entfernen: den Himmelshintergrund eines gestapelten, linearen Bilds modellieren und abziehen.

Dünner, angeleuchteter Dunst zieht als schräge Bänder durchs Bild, Stadtlicht hellt eine Seite auf. Darks und Flats
helfen dagegen nicht, denn es ist echter Himmel. GradientCorrection von PixInsight („Fertig entwickeln“) nimmt nur den
groben Verlauf weg. Hier:
  1. Raster: Median je Kachel – einzelne schwache Sterne fallen heraus.
  2. Maske: helle Sterne mit ihrem Hof (zusammenhängend mit einem Kern) und die geschützten Bereiche (Nebel).
  3. Modell: Gauß-Mittel des freien Himmels; in der Maske gilt die gröbere Umgebung, der Nebel bleibt also stehen.
  4. Abziehen, die mittlere Himmelshelligkeit je Farbe bleibt.
Dazu auf Wunsch das feste Zeilen- und Spaltenmuster des Sensors: Auf dem geglätteten Himmel fällt es sonst auf.

Was das Modell nicht unterscheiden kann: sehr schwache, großflächige Nebel außerhalb der geschützten Bereiche sehen aus
wie Dunst und verschwinden mit. Für Milchstraße und bildfüllende Nebel deshalb nur „gradient“ (Fläche 2. Ordnung).

Längen gelten für 5490 Pixel Breite (volle Auflösung der 6D) und werden auf die Bildbreite umgerechnet. Werte in ADU.
"""
import os
import shutil

import imaging

np = imaging.np

SUFFIX = "_ohne-gradient"
MODES = {"fein": "schmale Bänder", "breit": "breite Bänder", "gradient": "nur Gradient"}
REFERENCE = 5490.0
TILE = 12                        # Kachel des Rasters
COARSE, FINE, WIDE = 70.0, 36.0, 160.0      # Gauß-Breite (σ) des Modells: erster und zweiter Durchgang, breite Bänder
MIN_SKY = 0.15                   # so viel Himmel muss nach Sternen und geschützten Bereichen übrig sein
MAX_REGIONS = 40
STEPS = ("Stapel laden", "Himmel messen", "Zeilen- und Spaltenmuster entfernen", "Himmel glätten", "Speichern")
SUGGEST_BRIGHT, SUGGEST_RED = 6.0, 4.0      # Vorschläge: so viele Streuungen heller bzw. röter als der Himmel ringsum
SUGGEST_SIZE = 110                          # … und mindestens so ausgedehnt (Pixel)


class Scale:
    """Umrechnung der Längen auf die Bildbreite."""
    def __init__(self, width):
        self.u = width / REFERENCE
        self.k = max(2, int(round(TILE * self.u)))

    def tiles(self, pixels):
        return max(0.6, pixels * self.u / self.k)


# ---------------------------------------------------------------- Werkzeuge
def tiles(a, k):
    """Median je k×k-Kachel → (Zeilen, Spalten, 3)."""
    h, w = a.shape[0] // k, a.shape[1] // k
    out = np.empty((h, w, a.shape[2]), np.float64)
    for c in range(a.shape[2]):
        block = a[:h * k, :w * k, c].reshape(h, k, w, k).transpose(0, 2, 1, 3).reshape(h, w, k * k)
        out[..., c] = np.median(block, axis=2)
    return out


def _blur1(a, sigma, axis):
    """Gauß entlang einer Achse, außerhalb des Bilds 0 (wer mittelt, teilt durch die ebenso geglättete Maske)."""
    r = max(1, int(3.5 * sigma))
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    n = a.shape[axis] + 2 * r
    k = np.fft.rfft(g / g.sum(), n)
    f = np.fft.irfft(np.fft.rfft(a, n, axis=axis) * (k[:, None] if axis == 0 else k[None, :]), n, axis=axis)
    return np.take(f, np.arange(r, r + a.shape[axis]), axis=axis)


def _blur(a, sigma):
    return _blur1(_blur1(a, sigma, 0), sigma, 1)


def _mad(x):
    return 1.4826 * float(np.median(np.abs(x - np.median(x)))) if x.size else 0.0


def _grow(mask):
    g = mask.copy()
    g[1:] |= mask[:-1]
    g[:-1] |= mask[1:]
    g[:, 1:] |= mask[:, :-1]
    g[:, :-1] |= mask[:, 1:]
    return g


def _fill(m, w, sigmas):
    """Mittel des freien Himmels, grob → fein: Wo auf einer Skala wenig Himmel frei ist, gilt die gröbere."""
    out = None
    for s in sorted(sigmas, reverse=True):
        den = _blur(w, s)
        here = _blur(m * w, s) / np.maximum(den, 1e-6)
        if out is None:
            out = here
        else:
            t = np.clip(den / 0.35, 0, 1)
            t = t * t * (3 - 2 * t)
            out = out * (1 - t) + here * t
    return out


def region_mask(shape, regions):
    """Geschützte Ellipsen {x, y, rx, ry} (Anteile an Breite bzw. Höhe) → Maske im Raster."""
    y, x = (np.mgrid[0:shape[0], 0:shape[1]] + 0.5) / np.array(shape[:2], float)[:, None, None]
    mask = np.zeros(shape[:2], bool)
    for r in regions or []:
        mask |= ((x - r["x"]) / max(r["rx"], 1e-4)) ** 2 + ((y - r["y"]) / max(r["ry"], 1e-4)) ** 2 < 1
    return mask


def _free_sky(b, guard, sc, sigma):
    """1 = freier Himmel, 0 = heller Stern mit Hof oder geschützt. Ein Hof zählt nur zusammenhängend mit einem
    Sternkern: Kanten von Dunstbändern haben keinen und bleiben im Modell."""
    lum = b.mean(2)
    w = np.where(guard, 0.0, 1.0)
    scales = [sc.tiles(s) for s in (sigma * 1.5, max(250.0, sigma * 3), max(700.0, sigma * 6))]
    for _ in range(6):
        r = lum - _fill(lum, w, scales)
        s = _mad(r[w > 0]) or 1e-6
        low, core = r > 2.5 * s, r > 8 * s
        for _ in range(25):
            core = _grow(core) & low | core
        w = np.where((_blur(core.astype(float), 1.2) > 0.12) | (r < -5 * s) | guard, 0.0, 1.0)
        if w.mean() < MIN_SKY:
            break
    return w


def _upsample(m, shape, k):
    """Raster → volle Größe, bilinear zwischen den Kachelmitten."""
    h, w = shape
    y = np.clip((np.arange(h) + 0.5) / k - 0.5, 0, m.shape[0] - 1)
    x = np.clip((np.arange(w) + 0.5) / k - 0.5, 0, m.shape[1] - 1)
    y0, x0 = np.minimum(y.astype(int), m.shape[0] - 2), np.minimum(x.astype(int), m.shape[1] - 2)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    rows = m[y0] * (1 - fy) + m[y0 + 1] * fy
    return (rows[:, x0] * (1 - fx) + rows[:, x0 + 1] * fx).astype(np.float32)


def _surface(m, w):
    """Fläche 2. Ordnung durch den freien Himmel, Ausreißer verworfen – nur der Gradient."""
    y, x = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(float)
    x, y = x / m.shape[1] - 0.5, y / m.shape[0] - 0.5
    a = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1).reshape(-1, 6)
    v, use = m.ravel(), w.ravel() > 0
    for _ in range(8):
        fit = a @ np.linalg.lstsq(a[use], v[use], rcond=None)[0]
        r = v - fit
        s = _mad(r[use]) or 1e-6
        use = (w.ravel() > 0) & (np.abs(r - np.median(r[use])) < 2.5 * s)
    return fit.reshape(m.shape)


def _model(b, regions, sc, sigma):
    """→ (Modell im Raster, Maske des freien Himmels). sigma None = nur die Fläche 2. Ordnung."""
    guard = region_mask(b.shape, regions)
    w = _free_sky(b, guard, sc, sigma or WIDE)
    if w.mean() < MIN_SKY:
        raise ValueError("Zu wenig freier Himmel (%d %%) – weniger oder kleinere Bereiche schützen" % (100 * w.mean()))
    if sigma:
        scales = [sc.tiles(s) for s in (sigma, max(160.0, sigma * 2), max(350.0, sigma * 3), 800.0)]
        m = np.stack([_fill(b[..., c], w, scales) for c in range(b.shape[2])], -1)
    else:
        m = np.stack([_surface(b[..., c], w) for c in range(b.shape[2])], -1)
    return m, w


def _subtract(a, m, w, b, sc):
    """Modell abziehen (an Ort und Stelle), die mittlere Himmelshelligkeit je Farbe bleibt."""
    for c in range(a.shape[2]):
        a[..., c] -= _upsample(m[..., c], a.shape[:2], sc.k) - np.float32(np.median(b[..., c][w > 0]))


def _remove_pattern(a, regions, sc):
    """Festes Zeilen- und Spaltenmuster: Mittel des freien Himmels entlang der Zeile bzw. Spalte, gegen das lokale
    Modell gemessen. → Streuung des entfernten Musters (ADU, Grün)."""
    m, w = _model(tiles(a, sc.k), regions, sc, COARSE)
    ok = np.kron(w, np.ones((sc.k, sc.k))) > 0
    ok = np.pad(ok, ((0, a.shape[0] - ok.shape[0]), (0, a.shape[1] - ok.shape[1])), mode="edge")
    removed = 0.0
    for c in range(a.shape[2]):
        r = a[..., c] - _upsample(m[..., c], a.shape[:2], sc.k)
        s = _mad(r[::4, ::4])
        total = np.zeros_like(r)
        for axis, length in ((0, 700.0), (1, 600.0), (0, 700.0)):
            med = float(np.median(r[ok][::7]))
            good = ok & (np.abs(r - med) < 2.5 * s)
            sig = max(20.0, length * sc.u)
            den = _blur1(good.astype(np.float32), sig, axis)
            p = _blur1(np.where(good, r - med, 0), sig, axis) / np.maximum(den, 0.05)
            p = (p * np.clip(den / 0.3, 0, 1)).astype(np.float32)
            p -= np.float32(np.median(p[::4, ::4]))
            r -= p
            total += p
        a[..., c] -= total
        if c == 1:
            removed = float(total.std())
    return removed


# ---------------------------------------------------------------- Nebel vorschlagen
def _components(mask):
    """Zusammenhängende Flächen → [(Zeilen, Spalten), …]."""
    todo, out = mask.copy(), []
    for y0, x0 in zip(*np.nonzero(mask)):
        if not todo[y0, x0]:
            continue
        todo[y0, x0] = False
        stack, ys, xs = [(y0, x0)], [], []
        while stack:
            y, x = stack.pop()
            ys.append(y)
            xs.append(x)
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < todo.shape[0] and 0 <= xx < todo.shape[1] and todo[yy, xx]:
                    todo[yy, xx] = False
                    stack.append((yy, xx))
        out.append((np.array(ys), np.array(xs)))
    return out


def suggest(b, sc):
    """Nebel (und große Sternhöfe) finden: ausgedehnt und deutlich heller oder röter als der Himmel ringsum. Dunst
    ist farblos und schwankt selbst kaum über die Schwelle. → [{x, y, rx, ry}], Anteile an Breite bzw. Höhe."""
    h, w = b.shape[:2]
    lum, red = b.mean(2), b[..., 0] - 0.5 * (b[..., 1] + b[..., 2])
    free = _free_sky(b, np.zeros((h, w), bool), sc, 350.0)
    if free.mean() < MIN_SKY:
        return []
    wide, hit = [sc.tiles(s) for s in (300, 600, 1200)], np.zeros((h, w), bool)
    for plane, limit in ((lum, SUGGEST_BRIGHT), (red, SUGGEST_RED)):
        q = _blur(plane - _fill(plane, free, wide), sc.tiles(30)) / np.maximum(_blur(np.ones((h, w)), sc.tiles(30)), .1)
        hit |= q - np.median(q) > limit * (_mad(q) or 1e-6)
    size = SUGGEST_SIZE * sc.u / sc.k                # kleinste Ausdehnung in Kacheln
    found = []
    for ys, xs in _components(_grow(hit)):
        if len(ys) < size * size:
            continue
        top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        margin = 0.15 * max(bottom - top, right - left) + 40 * sc.u / sc.k        # der Nebel läuft weiter aus
        found.append((len(ys), {"x": (left + right) / 2 / w, "y": (top + bottom) / 2 / h,
                                "rx": ((right - left) / 2 + margin) / w, "ry": ((bottom - top) / 2 + margin) / h}))
    found.sort(key=lambda f: -f[0])
    return [{k: round(float(v), 4) for k, v in r.items()} for _, r in found[:12]]


# ---------------------------------------------------------------- Ablauf
def clean_regions(regions):
    """Bereiche aus der Oberfläche prüfen → [{x, y, rx, ry}]."""
    out = []
    for r in regions or []:
        try:
            x, y, rx, ry = (float(r[k]) for k in ("x", "y", "rx", "ry"))
        except (TypeError, KeyError, ValueError):
            raise ValueError("Geschützte Bereiche unvollständig") from None
        if not all(np.isfinite(v) for v in (x, y, rx, ry)) or rx <= 0 or ry <= 0:
            raise ValueError("Geschützte Bereiche unvollständig")
        out.append({"x": round(min(1.0, max(0.0, x)), 4), "y": round(min(1.0, max(0.0, y)), 4),
                    "rx": round(min(1.0, rx), 4), "ry": round(min(1.0, ry), 4)})
    if len(out) > MAX_REGIONS:
        raise ValueError("Höchstens %d geschützte Bereiche" % MAX_REGIONS)
    return out


def load_tiles(path):
    """Ein Stapel für Vorschläge und Vorschau → (Raster, Maßstab, feineres Raster nur zum Ansehen, dessen Kachel)."""
    a = _load(path)
    sc = Scale(a.shape[1])
    k = max(1, sc.k // 2)
    return tiles(a, sc.k), sc, tiles(a, k), k


def _load(path):
    a, _ = imaging.read_image(path)
    if a.ndim != 3 or min(a.shape[:2]) < 200:
        raise ValueError("Nur farbige (debayerte) Stapel")
    return a if a.flags.writeable else a.copy()


def preview(b, sc, fine, k, regions, mode):
    """Wie flatten, nur im Raster → PNG des Ergebnisses im feineren Raster."""
    flat, _ = flatten_tiles(b, sc, regions, mode)
    gone = np.stack([_upsample((b - flat)[..., c], fine.shape[:2], sc.k / k) for c in range(b.shape[2])], -1)
    return picture(fine - gone)


def flatten_tiles(b, sc, regions, mode):
    """flatten im Raster → (geglättetes Raster, Maske des freien Himmels)."""
    b = b.copy()
    for sigma in {"fein": (COARSE, FINE), "breit": (WIDE,), "gradient": (None,)}[mode]:
        m, w = _model(b, regions, sc, sigma)
        b -= m - np.median(b[w > 0], axis=0)
    return b, w


def picture(b):
    """Raster hart gestreckt als PNG: Bänder und schwache Nebel sind zu sehen."""
    mid = np.median(b, axis=(0, 1))
    lum = (b - mid).mean(2)
    lo, hi = np.percentile(lum, [1, 97])
    span = max(hi - lo, 12 * _mad(lum), 1e-3)
    v = np.clip((b - mid - lo) / span * 0.75 + 0.05, 0, 1)
    return imaging.png_bytes((v * 255).astype(np.uint8))


def _unrest(b, w, sc):
    """Schwankung des freien Himmels auf der Breite der Bänder (ADU, Grün)."""
    s = sc.tiles(36)
    g = b[..., 1] - np.median(b[..., 1][w > 0])
    return float((_blur(g * w, s) / np.maximum(_blur(w, s), 0.05))[w > 0].std())


def flatten(path, dest, regions=(), mode="fein", pattern=True, progress=None):
    """Himmel eines Stapels glätten und als dest speichern. → {"path", "before", "after" (Schwankung des Himmels,
    ADU), "pattern" (entferntes Zeilen-/Spaltenmuster, ADU), "sky" (Anteil freier Himmel)}"""
    if mode not in MODES:
        raise ValueError("Unbekannte Einstellung: %s" % mode)
    step = progress or (lambda text: None)
    regions = clean_regions(regions)
    step(STEPS[0])
    a = _load(path)
    sc = Scale(a.shape[1])
    step(STEPS[1])
    b = tiles(a, sc.k)
    first = {"fein": COARSE, "breit": WIDE, "gradient": None}[mode]
    m, w = _model(b, regions, sc, first)
    before = _unrest(b, w, sc)
    _subtract(a, m, w, b, sc)
    removed = 0.0
    if pattern:
        step(STEPS[2])
        removed = _remove_pattern(a, regions, sc)
    step(STEPS[3])
    if mode == "fein":
        b = tiles(a, sc.k)
        m, w = _model(b, regions, sc, FINE)
        _subtract(a, m, w, b, sc)
    after = _unrest(tiles(a, sc.k), w, sc)
    step(STEPS[4])
    return {"path": save_like(path, dest, a), "before": round(before, 3), "after": round(after, 3),
            "pattern": round(removed, 3), "sky": round(float(w.mean()), 3)}


def dest_for(path):
    """Ziel neben dem Stapel. Nur XISF, dessen Bilddaten sich an Ort und Stelle ersetzen lassen, bleibt XISF."""
    stem, ext = os.path.splitext(path)
    if ext.lower() in imaging.XISF_EXT and not _plain_xisf(path):
        ext = ".fit"
    return stem + SUFFIX + ext


def _plain_xisf(path):
    _, info = imaging.read_xisf_header(path)
    return (info["format"] == "Float32" and not info["compression"] and not info["checksum"]
            and info["storage"] == "Planar" and info["byteorder"] == "little" and info["channels"] == 3
            and info["location"].startswith("attachment:"))


def save_like(path, dest, a):
    """a (ADU) speichern wie path: XISF als Kopie mit neuen Bilddaten (Kopf, Aufnahmedaten und Maske bleiben), sonst
    FITS mit den Angaben des Originals."""
    if dest.lower().endswith(imaging.XISF_EXT):
        _, info = imaging.read_xisf_header(path)
        _, offset, size = info["location"].split(":")
        data = (np.moveaxis(a, -1, 0) / np.float32(imaging.FULL_SCALE)).astype("<f4").tobytes()
        if len(data) != int(size):
            raise ValueError("XISF passt nicht zu seinem Kopf: %s" % os.path.basename(path))
        tmp = dest + ".tmp"
        try:
            shutil.copyfile(path, tmp)
            with open(tmp, "r+b") as f:
                f.seek(int(offset))
                f.write(data)
            os.replace(tmp, dest)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        return dest
    header, _ = imaging.image_header(path)
    skip = ("SIMPLE", "BITPIX", "EXTEND", "BZERO", "BSCALE", "ROWORDER", "DATAMIN", "DATAMAX", "CHECKSUM", "DATASUM")
    plain = {k: v.encode("ascii", "replace").decode() if isinstance(v, str) else v for k, v in header.items()}
    cards = [(k, v, None) for k, v in plain.items() if k not in skip and not k.startswith("NAXIS") and len(k) <= 8]
    imaging.write_fits(dest, a, cards)
    return dest
