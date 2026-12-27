"""Lichtabfall: Gehört ein Flat zur Optik der Lights? – am Bild gemessen, nicht am EXIF.

Teleskope und manuelle Objektive melden der Kamera weder Blende noch Brennweite noch Objektiv. Zwei verschiedene
Optiken sehen im EXIF dann gleich aus, und ein fremder Flat macht aus gleichmäßigem Himmel helle oder dunkle Ecken.
Der Lichtabfall verrät die Optik: Der Himmel eines Lights wird zum Rand hin genauso dunkler wie ein Flat, das mit
derselben Optik entstand. Teilt man das Light durch den Flat, bleibt höchstens ein schräger Verlauf übrig (Stadtlicht,
Mond), aber kein kreisförmiger. Dieser kreisförmige Rest zwischen Mitte und Ecke ist das Maß.

Gemessen an der echten 6D (371 Lights, 3 Sätze Flats, 2 Optiken): Mit dem richtigen Flat bleiben in einzelnen Bildern
höchstens 13 %, typisch 2–7 %; mit dem falschen 25–49 %. Was sich so nicht unterscheiden lässt: dieselbe Optik mit
gewandertem Staub oder gedrehter Kamera – dafür gilt unter passenden Flats der zeitlich nächste (saetze.py).

Je Bild werden 24 × 36 Felder gemessen (~0,35 s) und in <Ablage>/.vorschau/lichtabfall/ gemerkt.
"""
import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import calib
import imaging

np = imaging.np

GRID = (24, 36)                 # Felder (Zeilen, Spalten)
LIMIT = 0.12                    # so viel darf zwischen Mitte und Ecke übrig bleiben
N_LIGHTS, N_FLATS = 6, 3        # so viele Bilder je Serie genügen
MIN_SKY = 10.0                  # ADU über dem Schwarzwert: darunter ist der Himmel zu dunkel zum Messen
MAX_SCATTER, MIN_USED = 0.08, 0.7   # unruhiger als so (Landschaft, Wolken): keine Aussage
WORKERS = 3                     # Bilder gleichzeitig (je ~300 MB)


def sample(files, n=N_LIGHTS):
    """n bis 2n−1 gleichmäßig verteilte Bilder. Die Schrittweite ist eine Zweierpotenz: Wächst die Serie, bleiben die
    schon gemessenen Bilder in der Auswahl."""
    step = 1
    while len(files) >= 2 * step * n:
        step *= 2
    return files[::step]


# ---------------------------------------------------------------- Messen
def _cells(cfa):
    """Median je Feld im Grün des Bayer-Musters."""
    rows, cols = GRID
    h, w = cfa.shape[0] // 2 // rows, cfa.shape[1] // 2 // cols
    green = cfa[0:2 * rows * h:2, 1:2 * cols * w:2]
    return np.median(green.reshape(rows, h, cols, w)[:, ::3, :, ::3].transpose(0, 2, 1, 3).reshape(rows, cols, -1),
                     axis=2)


def measure(path):
    """RAW → Vektor: Helligkeit (Anteil bis zur Sättigung), dann 24 × 36 Felder im Grün (ADU ohne Schwarzwert)."""
    f = imaging.load_raw(path)
    return np.concatenate([[calib.frame_level(f)], (_cells(f.data) - f.black).ravel()]).astype(np.float32)


def _cached(path, cache):
    try:
        st = os.stat(path)
        name = hashlib.sha1(("%s|%d|%d" % (os.path.basename(path), st.st_mtime_ns, st.st_size)).encode()).hexdigest()
        saved = os.path.join(cache, name[:20] + ".npy") if cache else None
        if saved and os.path.isfile(saved):
            v = np.load(saved)
            if v.shape == (1 + GRID[0] * GRID[1],):
                return v
        v = measure(path)
    except Exception:                                    # halb geladen, kaputt, kein RAW: zählt nicht mit
        return None
    if saved:
        try:
            os.makedirs(cache, exist_ok=True)
            tmp = "%s.%d.teil" % (saved, id(v))
            with open(tmp, "wb") as f:
                np.save(f, v)
            os.replace(tmp, saved)
        except OSError:
            pass                                         # nur ein Zwischenspeicher
    return v


def _all(paths, cache):
    if np is None or imaging.missing() or not paths:
        return []
    with ThreadPoolExecutor(min(WORKERS, len(paths))) as pool:
        return [v for v in pool.map(lambda p: _cached(p, cache), paths) if v is not None]


def lights(files, cache=None):
    """Himmel einiger Lights einer Serie → Liste von Rastern."""
    return [v[1:].reshape(GRID) for v in _all(sample(files), cache)]


def flat(files, cache=None):
    """Ein Satz Flats → {"map": Raster (Median 1), "level": Helligkeit, "vignette": Lichtabfall der Ecken} oder None."""
    step = max(1, len(files) // N_FLATS)
    found = [v for v in _all(files[step // 2::step][:N_FLATS], cache) if np.median(v[1:]) > 0]
    if not found:
        return None
    grid = np.median([v[1:] / np.median(v[1:]) for v in found], axis=0).reshape(GRID)
    return _look(grid, round(float(np.median([v[0] for v in found])), 3))


def master(path, level=None):
    """Dasselbe für einen Master-Flat, dessen Rohbilder weg sind (FITS, schon ohne Offset)."""
    if np is None:
        return None
    try:
        grid = _cells(imaging.read_fits(path)[0])
        return _look(grid / np.median(grid), level) if np.median(grid) > 0 else None
    except (OSError, ValueError):
        return None


def _look(grid, level):
    return {"map": np.maximum(grid, 0.02), "level": level, "vignette": round(-falloff(grid)[0], 3)}


# ---------------------------------------------------------------- Vergleichen
def _terms():
    """Konstante, schräger Verlauf (x, y) und kreisförmiger Abfall (r², r⁴); r = 1 in den Ecken."""
    rows, cols = GRID
    half = np.hypot(cols, rows) / 2
    y, x = np.meshgrid((np.arange(rows) + 0.5 - rows / 2) / half, (np.arange(cols) + 0.5 - cols / 2) / half,
                       indexing="ij")
    r2 = x * x + y * y
    return np.stack([np.ones_like(x), x, y, r2, r2 * r2], -1).reshape(-1, 5)


def falloff(grid, rounds=6):
    """→ (Ecke gegen Mitte, Streuung, genutzter Anteil). Helle Felder (Nebel, Galaxie, Milchstraße, Lampen) fallen
    schrittweise heraus."""
    a, v = _terms(), (grid / np.median(grid)).ravel()
    ok = np.ones(v.shape, bool)
    for _ in range(rounds):
        c = np.linalg.lstsq(a[ok], v[ok], rcond=None)[0]
        r = v - a @ c
        s = 1.4826 * float(np.median(np.abs(r[ok]))) + 1e-6
        keep = (r < 2.5 * s) & (r > -4 * s)
        if keep.sum() < 100:
            break
        ok = keep
    return float((c[3] + c[4]) / max(c[0], 1e-6)), s, float(ok.mean())


def rest(skies, flat_map):
    """Kreisförmiger Rest der Lights nach dem Flat: 0 = passt genau, +0,4 = Ecken 40 % zu hell, −0,3 = 30 % zu dunkel;
    None = nicht messbar. Mond, Dunst und Dämmerung verfälschen einzelne Bilder nach oben, ein falscher Flat aber
    alle – deshalb zählt ein Bild aus dem besten Viertel, nicht der Mittelwert."""
    found = []
    for sky in skies:
        if np.median(sky) < MIN_SKY:
            continue
        corners, scatter, used = falloff(sky / flat_map)
        if scatter <= MAX_SCATTER and used >= MIN_USED:
            found.append(corners)
    return round(sorted(found, key=abs)[len(found) // 4], 3) if found else None
