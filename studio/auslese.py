"""Auslese: unbrauchbare Lights einer Sitzung erkennen – wie SubframeSelector und Blink in PixInsight.

Je Light wird gemessen: Himmelshelligkeit in 24 × 36 Feldern, Ort und Lichtmenge der Sterne, Sterndurchmesser (FWHM) und
Sternform. Bewertet wird im Vergleich mit den anderen Lights desselben Bildfelds und derselben Belichtung:
  * Wolken       Anteil der Felder, die deutlich heller sind als der klare Himmel. Der klare Himmel ist eine langsam
                 veränderliche Fläche durch die dunkelsten Bilder jedes Felds – Mond, Stadtlicht und Dämmerung, die sich
                 allmählich ändern, gelten deshalb nicht als Wolken.
  * Sternlicht   Lichtmenge derselben Sterne gegenüber den besten Bildern: Wolken ohne Stadtlicht machen den Himmel
                 nicht heller, aber die Sterne schwächer; ebenso Tau auf der Linse.
  * verdeckt     Anteil der Felder, die viel dunkler sind (Dach, Baum, Kuppel).
  * Schärfe und Form der Sterne (Wind, Fokus, Nachführung), Himmelshelligkeit insgesamt.
Ohne Vergleich gilt: Sind die Sterne Striche oder Scheiben, ist das Bild unbrauchbar – auch wenn alle so aussehen.

Was sich so nicht erkennen lässt: gleichmäßige Bewölkung über die ganze Serie (es fehlt der Vergleich) und einzelne
Flugzeug- oder Satellitenspuren (die verwirft das Stapeln ohnehin pixelweise).
"""
import os
from concurrent.futures import ThreadPoolExecutor

import imaging
import livestack

np = imaging.np

GRID = (24, 36)                 # Felder für den Himmel (Zeilen, Spalten)
COUNT_STARS = 1200              # so viele Sterne je Bild messen
REF_STARS = 600                 # die hellsten davon dienen zum Vergleich der Lichtmenge
WORKERS = 3                     # Bilder gleichzeitig (je ~300 MB)
CLOUD_MIN = 0.08                # ab 8 % heller als der klare Himmel gilt ein Feld als bewölkt …
DARK_MIN = 0.25                 # … ab 25 % dunkler als verdeckt
MIN_GROUP = 3                   # so viele gleichartige Lights braucht der Vergleich
# Feste Grenzen, gemessen im 7×7-Fenster von find_stars. Gute Nächte: Sternform 1,1–1,2 und FWHM 1,8–2,0 px
TRAILS = 2.0                    # Sternform: ab hier Striche, zum Ausrichten finden WBPP und Siril sie nicht mehr
BLUR = 4.0                      # FWHM (px): ab hier Scheiben – 10 px breit im vollen Bild
# Grenzen: Anteil bewölkt, Sternlicht, Anteil verdeckt; FWHM, Sternform und Himmel als Vielfaches des Üblichen
LEVELS = {
    "locker": {"clouds": 0.30, "light": 0.60, "dark": 0.15, "fwhm": 1.5, "elong": 1.5, "sky": 1.7},
    "mittel": {"clouds": 0.10, "light": 0.75, "dark": 0.05, "fwhm": 1.3, "elong": 1.3, "sky": 1.4},
    "streng": {"clouds": 0.02, "light": 0.88, "dark": 0.01, "fwhm": 1.15, "elong": 1.15, "sky": 1.2},
}
DEFAULT_LEVEL = "mittel"


# ---------------------------------------------------------------- Messen
def measure(path):
    """Ein Light → Messwerte (ohne Vergleich mit anderen)."""
    f = imaging.load(path)
    if f.cfa:
        x = f.data - np.float32(f.black)
        livestack.hot_filter(x)
        rgb = imaging.superpixel(x)
    else:
        rgb = f.data
    lum = rgb.sum(2)
    pts, fwhm, elong = livestack.find_stars(lum, max_stars=COUNT_STARS, details=True)
    flux, peak = np.zeros(0), np.zeros(0)
    if len(pts):
        r = lum - livestack.background(lum)
        iy, ix = np.rint(pts[:, 1]).astype(int), np.rint(pts[:, 0]).astype(int)
        oy, ox = np.mgrid[-3:4, -3:4]
        flux = r[iy[:, None, None] + oy, ix[:, None, None] + ox].sum((1, 2))
        peak = rgb[iy, ix].max(1)
    rows, cols = GRID
    h, w = rgb.shape[0] // rows, rgb.shape[1] // cols
    g = rgb[:rows * h, :cols * w, 1].reshape(rows, h, cols, w)[:, ::2, :, ::2]
    sky = np.median(g.transpose(0, 2, 1, 3).reshape(rows, cols, -1), axis=2)
    bright = slice(0, 300)
    meta = f.meta or {}
    return {"pts": pts, "flux": flux, "peak": peak, "sky": sky, "shape": lum.shape,
            "white": float(f.white - f.black), "stars": len(pts),
            "fwhm": float(np.median(fwhm[bright])) if len(pts) else None,
            "elong": float(np.median(elong[bright])) if len(pts) else None,
            "iso": meta.get("iso"), "exposure": meta.get("exposure"), "time": meta.get("time")}


def _measure_safe(path):
    """Eine halb geladene oder kaputte Datei darf nicht die ganze Prüfung kosten."""
    try:
        return measure(path)
    except Exception as e:
        return {"pts": np.zeros((0, 2)), "stars": 0, "fwhm": None, "elong": None, "error": str(e) or type(e).__name__,
                "iso": None, "exposure": None, "time": None}


def measure_all(paths, progress=None):
    """Mehrere zugleich (numpy und rawpy rechnen außerhalb des GIL); progress(i, n, Name) der Reihe nach."""
    out = []
    with ThreadPoolExecutor(min(WORKERS, max(1, (os.cpu_count() or 2) // 2))) as pool:
        for p, m in zip(paths, pool.map(_measure_safe, paths)):
            out.append(m)
            if progress:
                progress(len(out), len(paths), os.path.basename(p))
    return out


# ---------------------------------------------------------------- Vergleichen
def assign_fields(ms):
    """Jedem Bild ein Bildfeld zuordnen (die Sterne passen zusammen) → Nummer je Bild, None = kaum Sterne."""
    refs, out = [], []
    for m in ms:
        pts, hit = m["pts"][:livestack.MAX_STARS], None
        if len(pts) >= livestack.MIN_STARS:
            for k, ref in enumerate(refs):
                if livestack.register(pts, ref) is not None:
                    hit = k
                    break
            else:
                refs.append(pts)
                hit = len(refs) - 1
        out.append(hit)
    return out


def _same_exposure(a, b):
    ea, eb = a["exposure"], b["exposure"]
    return a["iso"] == b["iso"] and (ea == eb or bool(ea and eb and abs(ea / eb - 1) < 0.1))


def groups(ms, idx):
    """Nur Gleiches vergleichen: Bilder mit derselben ISO und (auf 10 %) derselben Belichtung."""
    out = []
    for i in idx:
        for g in out:
            if _same_exposure(ms[g[0]], ms[i]):
                g.append(i)
                break
        else:
            out.append([i])
    return out


def _mad(x):
    return 1.4826 * float(np.median(np.abs(x - np.median(x)))) if x.size else 0.0


def _times(ms):
    """Aufnahmezeiten auf −1 … 1, sonst gleichmäßig."""
    try:
        t = np.array([np.datetime64(m["time"].replace(" ", "T")).astype("datetime64[s]").astype(float) for m in ms])
    except (AttributeError, ValueError, TypeError):
        t = np.arange(len(ms), dtype=float)
    span = np.ptp(t)
    return (t - t.min()) / span * 2 - 1 if span > 0 else np.zeros(len(ms))


def _clear(ratio, t):
    """Klarer Himmel zu ratio (Bilder, Zeilen, Spalten): Fläche in Ort und Zeit durch die dunklen Werte – was darüber
    liegt (Wolken), wird Runde für Runde verworfen. → (Modell, Streuung)"""
    n, rows, cols = ratio.shape
    deg = 0 if n < 6 else 1 if n < 15 else 2
    y, x = np.mgrid[0:rows, 0:cols]
    space = np.stack([np.ones(rows * cols), (x.ravel() + 0.5) / cols - 0.5, (y.ravel() + 0.5) / rows - 0.5], -1)
    when = np.stack([t ** d for d in range(deg + 1)], -1)
    a = (when[:, None, :, None] * space[None, :, None, :]).reshape(n * rows * cols, -1)
    sub = np.zeros((n, rows, cols), bool)
    sub[:, ::2, ::2] = True                                      # jedes vierte Feld genügt
    a_fit, v = a[sub.ravel()], ratio[sub]
    good, spread = v <= np.median(v), 0.0
    for _ in range(12):
        c = np.linalg.lstsq(a_fit[good], v[good], rcond=None)[0]
        r = v - a_fit @ c
        spread = max(_mad(r[good]), 0.004)
        new = (r < 2.5 * spread) & (r > -4 * spread)
        if new.sum() < 3 * a.shape[1]:
            break
        good = new
    return np.maximum((a @ c).reshape(ratio.shape), 0.2), spread


def sky_excess(ms):
    """Himmel gegenüber dem klaren Himmel, je Bild und Feld (0 = klar, 0.5 = 50 % heller) → (Werte, Streuung)."""
    sky, t = np.stack([m["sky"] for m in ms]), _times(ms)
    floor = 3e-4 * ms[0]["white"]                                # fast schwarzer Himmel: nicht durch ~0 teilen
    sky = np.maximum(sky, 0) + floor
    ref = np.percentile(sky, 25, axis=0)
    for _ in range(3):
        clear, spread = _clear(sky / ref, t)
        excess = sky / ref / clear - 1
        with np.errstate(all="ignore"):
            level = np.where(np.abs(excess) < 3 * spread + 0.02, sky / clear, np.nan)
        known = np.isfinite(level).any(0)
        better = ref.copy()
        better[known] = np.nanmedian(level[:, known], axis=0)
        ref = better
    clear, spread = _clear(sky / ref, t)
    return sky / ref / clear - 1, spread


def clearest(ms, clouds):
    """Vergleichsbild für die Lichtmenge der Sterne: unter den weniger bewölkten das mit den hellsten Sternen – ein von
    dunklen Wolken oder Tau gedämpftes Bild fällt am Himmel allein nicht auf. Fehlende Sterne zählen als 0, sonst
    gewänne ein Bild, in dem nur noch die hellsten zu sehen sind."""
    shine = np.array([np.median(np.sort(np.append(m["flux"], np.zeros(120)))[::-1][20:120]) for m in ms])
    return int(np.argmax(np.where(clouds <= np.median(clouds), shine, -1.0)))


def star_light(ms, best):
    """Lichtmenge derselben Sterne je Bild, 1 = wie in den besten Bildern; None = nicht vergleichbar.
    best: Bild mit der klarsten Sicht, seine Sterne dienen als Liste."""
    ref = ms[best]
    use = (ref["peak"] < 0.7 * ref["white"]) & (ref["flux"] > 0)     # gesättigte Sterne messen falsch
    use &= np.cumsum(use) <= REF_STARS
    pts, flux = ref["pts"][use], ref["flux"][use]
    h, w = ref["shape"]
    light = np.full(len(ms), np.nan)
    if len(pts) < livestack.MIN_STARS:
        return light
    for i, m in enumerate(ms):
        got = livestack.register(m["pts"][:livestack.MAX_STARS], ref["pts"][:livestack.MAX_STARS])
        if got is None:
            continue
        q = livestack.project(np.linalg.inv(got[0]), pts)            # wo die Sterne in diesem Bild liegen müssten
        inside = (q[:, 0] > 12) & (q[:, 1] > 12) & (q[:, 0] < w - 12) & (q[:, 1] < h - 12)
        if inside.sum() < livestack.MIN_STARS:
            continue
        d = np.hypot(*(q[:, None, :] - m["pts"][None, :, :]).transpose(2, 0, 1))
        j = d.argmin(1)
        rel = np.where(d[np.arange(len(q)), j] < 2.5, m["flux"][j] / flux, 0.0)      # fehlt der Stern: 0
        light[i] = float(np.clip(rel[inside], 0, 1.5).mean())
    top = np.nanpercentile(light, 80)
    return np.minimum(light / top, 1.0) if top > 0 else light


def unusable(m):
    """Unbrauchbar, egal wie die übrigen Bilder aussehen → Grund oder None."""
    if (m["elong"] or 0) >= TRAILS:
        return "Strichspuren (%.1f : 1) – Nachführung aus?" % m["elong"]
    if (m["fwhm"] or 0) >= BLUR:
        return "Sterne stark unscharf (FWHM %.1f px) – Fokus?" % m["fwhm"]
    return None


def hopeless(ms, sample_of=0):
    """Ist kein einziges Bild brauchbar, lässt sich nichts ausrichten → Satz dazu, sonst "". sample_of: Die Bilder sind
    nur eine Stichprobe aus so vielen."""
    why = [unusable(m) for m in ms]
    if not why or not all(why):
        return ""
    trails = 2 * sum(w.startswith("Strich") for w in why) >= len(why)
    where = "allen %d Lights" % len(why) if len(why) > 1 else "diesem Light"
    if sample_of > len(why):
        where += " der Stichprobe (von %d)" % sample_of
    return "In %s sind die Sterne %s. So lässt sich nichts ausrichten und stapeln." % (
        where, "Striche – die Nachführung lief nicht mit" if trails else "stark unscharf – der Fokus stimmte nicht")


def evaluate(ms, fields, main):
    """Messwerte vergleichen → je Bild {clouds, dark, light, sky, map, …} (Anteile 0 … 1; None = kein Vergleich)."""
    out = [{"clouds": None, "dark": None, "light": None, "sky": None, "map": None, "usual": None} for _ in ms]
    for idx in groups(ms, [i for i, f in enumerate(fields) if f == main and f is not None]):
        if len(idx) < MIN_GROUP:
            continue
        part = [ms[i] for i in idx]
        excess, spread = sky_excess(part)
        limit = max(CLOUD_MIN, 5 * spread)
        clouds, dark = (excess > limit).mean((1, 2)), (excess < -DARK_MIN).mean((1, 2))
        light = star_light(part, clearest(part, clouds + dark))
        level = np.array([float(np.median(m["sky"])) for m in part])
        fine = [m for m in part if not unusable(m)] or part
        usual = {k: float(np.median([m[k] for m in fine if m[k]] or [0])) for k in ("fwhm", "elong")}
        usual["sky"] = float(np.percentile(level, 25))
        for n, i in enumerate(idx):
            # Raster als Ziffern: 0 = klar, 9 = mindestens doppelt so hell, „d“ = verdeckt
            cells = np.where(excess[n] > limit, np.clip((excess[n] * 9).astype(int), 1, 9), 0).ravel()
            text = "".join("d" if e < -DARK_MIN else str(c) for c, e in zip(cells, excess[n].ravel()))
            out[i] = {"clouds": round(float(clouds[n]), 3), "dark": round(float(dark[n]), 3),
                      "light": round(float(light[n]), 3) if np.isfinite(light[n]) else None,
                      "sky": round(float(level[n]), 1), "map": text, "usual": usual}
    return out


def judge(m, field, main, e, level=DEFAULT_LEVEL):
    """→ Gründe, dieses Bild auszusortieren (leer = brauchbar). m: Messwerte, e: Vergleich (evaluate)."""
    if m.get("error"):
        return ["nicht lesbar"]
    if field is None:
        return ["kaum Sterne (%d)" % m["stars"]]
    if unusable(m):
        return [unusable(m)]
    if field != main:
        return ["anderer Bildausschnitt"]
    lim, why, u = LEVELS[level], [], e["usual"]
    if not u:
        return why
    if e["clouds"] > lim["clouds"]:
        why.append("Wolken auf %.0f %% des Bilds" % (100 * e["clouds"]))
    if e["light"] is not None and e["light"] < lim["light"]:
        why.append("Sterne %.0f %% schwächer – Wolken, Tau?" % (100 * (1 - e["light"])))
    if e["dark"] > lim["dark"]:
        why.append("%.0f %% verdeckt – Dach, Baum?" % (100 * e["dark"]))
    if u["fwhm"] and m["fwhm"] and m["fwhm"] > max(lim["fwhm"] * u["fwhm"], u["fwhm"] + 0.2):
        why.append("Sterne unscharf (FWHM %.1f statt ~%.1f px) – Wind, Fokus?" % (m["fwhm"], u["fwhm"]))
    if u["elong"] and m["elong"] and m["elong"] > max(lim["elong"] * u["elong"], u["elong"] + 0.1):
        why.append("Sterne länglich (%.1f : 1 statt ~%.1f : 1) – Nachführung, Wind?" % (m["elong"], u["elong"]))
    if not why and e["sky"] > lim["sky"] * u["sky"] + 5:
        why.append("Himmel %.0f %% heller – Dämmerung, Licht?" % (100 * (e["sky"] / max(u["sky"], 1) - 1)))
    return why
