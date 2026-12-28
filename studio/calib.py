"""Kalibrier-Bibliothek: Master-Bias, -Darks, -Flats und -Dark-Flats als FITS, passende Auswahl, Master erstellen.

    <OUT>/Astro/Bibliothek/
        bias/       MASTER-BIAS_ISO3200_24C_n40_20261118-1530.fits
        darks/      MASTER-DARK_ISO3200_30s_14C_n20_20261118-2350.fits
        flats/      MASTER-FLAT_24mm_f4_ISO400_n25_20261119-0130.fits
        darkflats/  MASTER-DARKFLAT_ISO400_1-20s_n25_20261119-0140.fits

Alle Angaben stehen im FITS-Kopf (IMAGETYP, ISOSPEED, EXPTIME, CCD-TEMP, NCOMBINE, INSTRUME, DATE-OBS, FNUMBER,
FOCALLEN, LENS …), Siril liest die Dateien direkt. Ein Master entsteht aus RAWs in zwei Durchgängen: robuste Mitte
und Streuung je Pixel (ohne Minimum und Maximum), dann der Mittelwert ohne Ausreißer (κσ-Clipping, κ = 3) –
kosmische Strahlen oder ein Lichtblitz in einem Bild fallen heraus, ohne dass alle Bilder gleichzeitig im Speicher
liegen müssen.

Master-Flat: von jedem Flat wird der Master-Dark-Flat abgezogen (sonst der Master-Bias gleicher ISO, sonst der
Schwarzwert), dann wird jedes Flat auf die Helligkeit des ersten gebracht – im Modus Av schwankt die Zeit. Der
Master bleibt in ADU (ohne Offset); der Live-Stack normiert ihn je Farbkanal auf 1 (wie Sirils -equalize_cfa).

Welcher Master zu welchen Bildern passt, entscheidet saetze.py – nur nach den Daten der Bilder.
"""
import datetime
import json
import os
import threading
import time

import astro
import imaging
from imaging import np

KINDS = {"bias": {"folder": "bias", "label": "Bias", "imagetyp": "Master Bias", "prefix": "MASTER-BIAS",
                  "source": "biases"},
         "dark": {"folder": "darks", "label": "Dark", "imagetyp": "Master Dark", "prefix": "MASTER-DARK",
                  "source": "darks"},
         "flat": {"folder": "flats", "label": "Flat", "imagetyp": "Master Flat", "prefix": "MASTER-FLAT",
                  "source": "flats"},
         "darkflat": {"folder": "darkflats", "label": "Dark-Flat", "imagetyp": "Master Dark Flat",
                      "prefix": "MASTER-DARKFLAT", "source": "darkflats"}}
KIND_ORDER = list(KINDS)
SHARED = ("bias", "dark")    # Masters, die alle Studios über den Rechner teilen – Flats nicht: Sie gelten nur für eine
                             # Optik und veralten, sobald der Staub wandert
KAPPA = 3.0
MIN_FRAMES = 3
LIBRARY_FOLDER = "Bibliothek"
SETTINGS = "einstellungen.json"
DARK_TOL = 5.0               # °C, um die Darks neben den Lights liegen dürfen (Vorgabe, einstellbar)
DARK_MIN_EXPOSURE = 0.8      # kürzere „Darks“ sind Bias (kein Wärmesignal); unter 1 s, weil Bulb-Zeiten schwanken
FLAT_LEVEL = (0.2, 0.8)      # Helligkeit der Flats (Anteil bis zur Sättigung): darunter/darüber Hinweis
DARKFLAT_TOL = 0.25          # Zeit der Dark-Flats zu den Flats (Av schwankt um Drittelstufen)


def optics_of(meta):
    """Blende, Brennweite, Objektiv aus Metadaten oder einem Bibliothekseintrag."""
    return {k: meta.get(k) for k in ("fnumber", "focal", "lens")}


def optics_mismatch(a, b):
    """→ (passt nicht?, Anzahl unbekannter Angaben). Unbekannt (manuelles Objektiv) zählt nicht als Widerspruch."""
    unknown = 0
    for key, tol in (("fnumber", 0.06), ("focal", 0.03), ("lens", None)):
        x, y = a.get(key), b.get(key)
        if x is None or y is None:
            unknown += 1
        elif (x != y) if tol is None else abs(x - y) > tol * max(abs(x), abs(y)):
            return True, unknown
    return False, unknown


def optics_label(o):
    parts = []
    if o.get("focal"):
        parts.append("%g mm" % o["focal"])
    if o.get("fnumber"):
        parts.append("f/%g" % o["fnumber"])
    return " · ".join(parts) or "Optik unbekannt"


def flat_level(path):
    """Helligkeit eines RAW-Flats als Anteil bis zur Sättigung (Mitte des Bilds) – für die Rückmeldung beim
    Aufnehmen. Ideal 0,3–0,6; Av belichtet ohne Korrektur meist zu dunkel (~0,15)."""
    return frame_level(imaging.load_raw(path))


def frame_level(f):
    h, w = f.data.shape
    y0, x0 = h // 6 * 2, w // 6 * 2                   # gerade: Bayer-Muster bleibt ausgerichtet
    core = f.data[y0:h - y0, x0:w - x0]
    level = max(float(np.median(core[i::4, j::4])) for i in (0, 1) for j in (0, 1))    # hellster Farbkanal
    return max(0.0, (level - f.black) / max(f.white - f.black, 1.0))


class Library:
    def __init__(self, root):
        self.root = root
        self.lock = threading.Lock()
        self.cache = {}                 # Pfad → (Änderungszeit, Eintrag)
        self.seq = 0                    # zählt hoch, wenn sich etwas ändert – die Oberfläche lädt dann neu

    def folder(self, kind):
        return os.path.join(self.root, KINDS[kind]["folder"])

    def changed(self):
        with self.lock:
            self.seq += 1

    @property
    def dark_tol(self):
        """Erlaubte Temperaturabweichung der Darks (°C) – steht in Bibliothek/einstellungen.json."""
        try:
            with open(os.path.join(self.root, SETTINGS), encoding="utf-8") as f:
                return min(20.0, max(1.0, float(json.load(f)["dark_tol"])))
        except (OSError, ValueError, KeyError, TypeError):
            return DARK_TOL

    @dark_tol.setter
    def dark_tol(self, value):
        os.makedirs(self.root, exist_ok=True)
        tmp = os.path.join(self.root, "." + SETTINGS + ".teil")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"dark_tol": float(value)}, f)
        os.replace(tmp, os.path.join(self.root, SETTINGS))
        self.changed()

    def list(self):
        out = []
        with self.lock:
            for kind in KINDS:
                d = self.folder(kind)
                if not os.path.isdir(d):
                    continue
                for name in os.listdir(d):
                    if not name.lower().endswith(imaging.FITS_EXT):
                        continue
                    path = os.path.join(d, name)
                    try:
                        mtime = os.path.getmtime(path)
                        hit = self.cache.get(path)
                        if not hit or hit[0] != mtime:
                            hit = (mtime, self._entry(kind, path))
                            self.cache[path] = hit
                        out.append(hit[1])
                    except (OSError, ValueError, KeyError):
                        continue                # halb geschriebene oder fremde Datei
        out.sort(key=lambda e: (KIND_ORDER.index(e["kind"]), e["iso"] or 0, e["exposure"] or 0, e["date"] or ""))
        return out

    def _entry(self, kind, path):
        h, _ = imaging.read_fits_header(path)
        return {"id": KINDS[kind]["folder"] + "/" + os.path.basename(path), "kind": kind,
                "label": KINDS[kind]["label"], "name": os.path.basename(path),
                "iso": h.get("ISOSPEED"), "exposure": h.get("EXPTIME"), "temp": h.get("CCD-TEMP"),
                "tmin": h.get("TEMPMIN"), "tmax": h.get("TEMPMAX"), "n": h.get("NCOMBINE"),
                "date": h.get("DATE-OBS"), "model": h.get("INSTRUME"), "w": h.get("NAXIS1"), "h": h.get("NAXIS2"),
                "median": h.get("MEDIAN"), "noise": h.get("NOISE"), "hot": h.get("HOTPIX"),
                "fnumber": h.get("FNUMBER") or None, "focal": h.get("FOCALLEN") or None, "lens": h.get("LENS") or None,
                "level": h.get("FLATLVL"), "vignette": h.get("VIGNET"), "flatcal": h.get("FLATCAL"),
                "source": h.get("SOURCE"), "first": h.get("FIRSTIMG"), "created": h.get("DATE"),
                "size": os.path.getsize(path)}

    def path(self, mid):
        folder, _, name = str(mid).partition("/")
        if folder not in [k["folder"] for k in KINDS.values()] or not name or os.path.basename(name) != name:
            raise ValueError("Unbekannter Master: %s" % mid)
        return os.path.join(self.root, folder, name)

    def shared_path(self, mid):
        """Wie path(), aber nur Bias und Darks als FITS und nichts Verstecktes – für Namen, die über das Netz kommen."""
        path, (folder, name) = self.path(mid), str(mid).split("/")
        if (folder not in [KINDS[k]["folder"] for k in SHARED] or name.startswith(".") or "\\" in name or "\0" in name
                or not name.lower().endswith(imaging.FITS_EXT)):
            raise ValueError("Kein Master-Bias oder -Dark: %s" % mid)
        return path

    def shared(self):
        """Die Masters, die sich Studios über den Rechner teilen."""
        return [e for e in self.list() if e["kind"] in SHARED]

    def get(self, mid):
        return next((e for e in self.list() if e["id"] == mid), None)

    def delete(self, mid):
        os.remove(self.path(mid))
        self.changed()


def check_master(path):
    """Ist das ein vollständiges FITS-Bild? Sonst ValueError – bevor eine halbe Datei in die Bibliothek kommt."""
    h, pos = imaging.read_fits_header(path)
    try:
        size = abs(h["BITPIX"]) // 8
        for i in range(h["NAXIS"]):
            size *= h["NAXIS%d" % (i + 1)]
        ok = h["SIMPLE"] is True and h["NAXIS"] >= 2 and size > 0 and os.path.getsize(path) >= pos + size
    except (KeyError, TypeError):
        ok = False
    if not ok:
        raise ValueError("Kein vollständiges FITS-Bild")


# ---------------------------------------------------------------- Quellen für Masters und Live-Stack
def sources(astro_dir):
    """Sitzungsordner mit RAW-Kalibrierbildern (für Masters) und Lights (zum Nachstacken)."""
    out = []
    if not os.path.isdir(astro_dir):
        return out
    folders = [(k, KINDS[k]["source"]) for k in KINDS] + [("light", "lights")]
    for session in sorted(os.listdir(astro_dir), reverse=True):
        base = os.path.join(astro_dir, session)
        if session == LIBRARY_FOLDER or not os.path.isdir(base):
            continue
        row = {"session": session}
        for key, folder in folders:
            d = os.path.join(base, folder)
            files = os.listdir(d) if os.path.isdir(d) else []
            row[key] = sum(1 for f in files if imaging.kind_of(f) == "raw")
            if key == "light":
                row["light_jpeg"] = sum(1 for f in files if imaging.kind_of(f) == "jpeg")
        if any(row[k] for k, _ in folders) or row["light_jpeg"]:
            out.append(row)
    return out


def source_files(astro_dir, session, folder):
    if os.path.basename(session) != session or session in ("", ".", ".."):
        raise ValueError("Ungültiger Sitzungsordner")
    d = os.path.join(astro_dir, session, folder)
    return sorted(os.path.join(d, f) for f in os.listdir(d)) if os.path.isdir(d) else []


# ---------------------------------------------------------------- Master erstellen
def _robust(a):
    sample = a.ravel()[::97]
    med = float(np.median(sample))
    return med, 1.4826 * float(np.median(np.abs(sample - med)))


def _trim_correction(n):
    """Faktor für die Streuung ohne Minimum und Maximum, damit sie der Streuung aller n Werte entspricht
    (Monte-Carlo mit Normalverteilung; bei n = 4 ≈ 2,6, bei n = 20 ≈ 1,25)."""
    if n < 4:
        return 1.0
    x = np.sort(np.random.default_rng(0).normal(size=(20000, n)), axis=1)[:, 1:-1]
    return float(1 / np.sqrt(x.var(axis=1).mean()))


def _center_level(x):
    """Helligkeit eines kalibrierten Flats: Median des Grüns im mittleren Drittel."""
    h, w = x.shape
    y0, x0 = h // 6 * 2, w // 6 * 2
    return float(np.median(x[y0:h - y0:2, x0 + 1:w - x0:2][::2, ::2]))


def _vignette(x):
    """Lichtabfall eines Flats: 1 − (Ecken / Mitte), im Grün, je Ecke ein Feld von 1/12 der Breite."""
    g = x[0::2, 1::2]
    h, w = g.shape
    b = max(4, w // 12)
    corners = [g[:b, :b], g[:b, -b:], g[-b:, :b], g[-b:, -b:]]
    center = g[h // 2 - b // 2:h // 2 + b // 2, w // 2 - b // 2:w // 2 + b // 2]
    c = float(np.median(center))
    return 1 - float(np.mean([np.median(q) for q in corners])) / c if c > 0 else None


def _tag(value, unit_fmt):
    return unit_fmt % value if value else None


def build_master(library, kind, frames, progress=None, log=print, exposure=None, source=None, flatcal=None,
                 replace=()):
    """Master aus RAW-Dateien [(Pfad, Metadaten), …], meist einem Satz (saetze.py). progress(phase, fertig, gesamt).
    source: Sitzungsordner (steht im FITS-Kopf, damit der Master zu seinen Rohbildern findet).
    flatcal: Bibliothekseintrag, der von Flats abgezogen wird (Master-Dark-Flat oder -Bias), sonst der Schwarzwert.
    replace: überholte Masters derselben Bilder – sie verschwinden erst, wenn der neue fertig gerechnet ist.
    → Eintrag der Bibliothek."""
    problem = imaging.missing()
    if problem:
        raise RuntimeError(problem)
    n = len(frames)
    if n < MIN_FRAMES:
        raise ValueError("Zu wenige RAW-Bilder (%d) – mindestens %d" % (n, MIN_FRAMES))
    metas = [m for _, m in frames]
    if exposure is None:
        exps = sorted(m["exposure"] for m in metas if m["exposure"])
        exposure = exps[len(exps) // 2] if exps else None
    if kind == "dark" and exposure and exposure < DARK_MIN_EXPOSURE:
        raise ValueError("Darks mit 1/%d s sind eigentlich Bias – als Master-Bias erstellen (Ordner biases) oder "
                         "Darks mit der Zeit der Lights aufnehmen" % round(1 / exposure))
    progress = progress or (lambda *a: None)
    info = KINDS[kind]
    t0 = time.time()
    flat = kind == "flat"
    cal, scales = None, []

    def load(i, path):
        """RAW laden; Flats: Kalibrierung abziehen und auf die Helligkeit des ersten Flats bringen."""
        nonlocal cal, flatcal
        f = imaging.load_raw(path)
        if flat:
            if i == 0 and not scales and flatcal:
                cal = imaging.read_fits(library.path(flatcal["id"]))[0]
                if cal.shape != f.data.shape:
                    cal, flatcal = None, None
            f.data -= cal if cal is not None else np.float32(f.black)
            if len(scales) <= i:
                level = _center_level(f.data)
                if level <= 0:
                    raise ValueError("Flat ohne Licht: %s" % os.path.basename(path))
                scales.append(level)
            f.data *= np.float32(scales[0] / scales[i])
        return f

    # Durchgang 1: Summe, Quadratsumme, Minimum und Maximum je Pixel (relativ zum ersten Bild – bleibt in
    # float32 genau). Mitte und Streuung ohne Minimum und Maximum: ein Ausreißer bläht sonst die Streuung so
    # auf, dass er bei wenigen Bildern nie über κσ liegt (bei 3–4 Bildern ist die Mitte der Median).
    ref = s = ss = mx = mn = None
    first, noise = None, 0.0
    for i, (path, _) in enumerate(frames):
        f = load(i, path)
        x = f.data
        if ref is None:
            first, ref = f, x.copy()
            s, ss = np.zeros_like(x), np.zeros_like(x)
            mx, mn = np.full_like(x, -np.inf), np.full_like(x, np.inf)
        elif x.shape != ref.shape:
            raise ValueError("Bildgröße passt nicht: %s" % os.path.basename(path))
        x -= ref
        if i == 1:
            noise = _robust(x)[1] / 2 ** 0.5             # Rauschen eines Einzelbilds (aus der Differenz)
        s += x
        np.maximum(mx, x, out=mx)
        np.minimum(mn, x, out=mn)
        x *= x
        ss += x
        progress("Durchgang 1 von 2", i + 1, 2 * n)
    s -= mx
    s -= mn
    s /= n - 2                                           # s = robuste Mitte
    mx *= mx
    mn *= mn
    ss -= mx
    ss -= mn
    del mx, mn
    ss /= n - 2
    ss -= s * s
    np.maximum(ss, 0, out=ss)
    np.sqrt(ss, out=ss)
    ss *= _trim_correction(n)                            # ss = Streuung
    np.maximum(ss, noise, out=ss)                        # nie kleiner als das Rauschen eines Bilds
    s += ref
    del ref
    ss *= KAPPA
    ss += 1.0                                            # mindestens 1 ADU Spielraum (ganzzahlige Rohwerte)

    # Durchgang 2: Mittelwert ohne Ausreißer
    acc = np.zeros_like(s)
    cnt = np.zeros(s.shape, np.uint16)
    for i, (path, _) in enumerate(frames):
        x = load(i, path).data
        ok = np.abs(x - s) <= ss
        x[~ok] = 0
        acc += x
        cnt += ok
        progress("Durchgang 2 von 2", n + i + 1, 2 * n)
    master = np.where(cnt > 0, acc / np.maximum(cnt, 1), s).astype(np.float32)
    rejected = 1 - float(cnt.sum(dtype=np.float64)) / (n * cnt.size)
    del acc, cnt, s, ss

    med, noise = _robust(master)
    hot = int(np.count_nonzero(master > med + max(10 * noise, 20.0))) if kind == "dark" else None
    temps = [m["temp"] for m in metas if m["temp"] is not None]
    iso = metas[0]["iso"]
    when = metas[0]["time"] or time.strftime("%Y-%m-%d %H:%M:%S")
    temp = round(sum(temps) / len(temps), 1) if temps else None
    optics = optics_of(metas[0])
    level = vignette = None
    if flat:
        level = round(scales[0] / max(first.white - first.black, 1.0), 3)
        vignette = _vignette(master)
        vignette = round(vignette, 3) if vignette is not None else None

    parts = [info["prefix"]]
    if flat:
        parts += [p for p in (_tag(optics["focal"], "%gmm"), _tag(optics["fnumber"], "f%g")) if p]
    parts.append("ISO%s" % (iso or "--"))
    if kind in ("dark", "darkflat"):
        parts.append(astro.exposure_tag(exposure))
    if temp is not None and not flat:
        parts.append("%dC" % round(temp))
    stamp = when.replace("-", "").replace(":", "").replace(" ", "-")[:13]
    parts += ["n%d" % n, stamp]
    os.makedirs(library.folder(kind), exist_ok=True)
    for mid in replace:
        if os.path.exists(library.path(mid)):
            os.remove(library.path(mid))
            log("Ersetzt: %s" % os.path.basename(mid))
    name = "_".join(parts)
    path = os.path.join(library.folder(kind), name + ".fits")
    k = 2
    while os.path.exists(path):
        path = os.path.join(library.folder(kind), "%s_%d.fits" % (name, k))
        k += 1
    cards = [
        ("IMAGETYP", info["imagetyp"], "Bildtyp"), ("INSTRUME", first.meta["model"] or "", "Kamera"),
        ("ISOSPEED", iso, "ISO"), ("EXPTIME", float(exposure) if exposure else None, "Belichtung [s]"),
        ("CCD-TEMP", temp, "mittlere Sensortemperatur [C]"),
        ("TEMPMIN", min(temps) if temps else None, "[C]"), ("TEMPMAX", max(temps) if temps else None, "[C]"),
        ("NCOMBINE", n, "Anzahl Einzelbilder"), ("DATE-OBS", when.replace(" ", "T"), "erstes Bild"),
        ("BAYERPAT", "RGGB", ""), ("XBAYROFF", 0, ""), ("YBAYROFF", 0, ""),
        ("STACKMTH", "kappa-sigma mean", "zwei Durchgaenge"), ("CLIPKAPP", KAPPA, ""),
        ("CLIPFRAC", round(rejected, 5), "Anteil verworfener Werte"),
        ("BLACKLVL", first.black, "Schwarzwert der Kamera [ADU]"), ("WHITELVL", first.white, "[ADU]"),
        ("MEDIAN", round(med, 2), "[ADU]"), ("NOISE", round(noise, 3), "robuste Streuung [ADU]"),
        ("HOTPIX", hot, "Pixel > Median + max(10 sigma, 20 ADU)"),
        ("FNUMBER", optics["fnumber"], "Blende"), ("FOCALLEN", optics["focal"], "Brennweite [mm]"),
        ("LENS", optics["lens"], "Objektiv"),
        ("FLATLVL", level, "Helligkeit der Flats (Anteil bis Saettigung)"),
        ("VIGNET", vignette, "Lichtabfall Ecken gegen Mitte"),
        ("FLATCAL", (flatcal["name"] if flatcal else "Schwarzwert %d" % first.black) if flat else None,
         "von den Flats abgezogen"),
        ("SOURCE", source, "Sitzungsordner"), ("FIRSTIMG", os.path.basename(frames[0][0]), "erstes Bild"),
        ("CREATOR", "6D Studio", ""), ("DATE", datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), "erstellt"),
    ]
    imaging.write_fits(path, master, [c for c in cards if c[1] is not None])
    library.changed()
    extra = ""
    if flat:
        extra = " · %s · Helligkeit %d %% · Ecken %d %% dunkler · abgezogen: %s" % (
            optics_label(optics), round(100 * level), round(100 * (vignette or 0)),
            flatcal["name"] if flatcal else "Schwarzwert")
        if not FLAT_LEVEL[0] <= level <= FLAT_LEVEL[1]:
            log("⚠️ Flats %s belichtet (%d %%) – ideal 30–60 %%" % ("zu dunkel" if level < FLAT_LEVEL[0] else "zu hell",
                                                                 round(100 * level)))
    log("✔︎ Master-%s: %s (%d Bilder, %.0f s)%s" % (info["label"], os.path.basename(path), n, time.time() - t0, extra))
    return library.get(KINDS[kind]["folder"] + "/" + os.path.basename(path))
