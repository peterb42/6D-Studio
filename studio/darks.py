"""Darkverwaltung: alle Darks als Sätze – und welcher davon zu den Lights einer Sitzung passt.

Ein Satz sind die Darks einer Sitzung mit gleicher Kamera, ISO und Belichtungszeit, deren Sensortemperatur nah
beieinander liegt. Es gibt keine eigene Datenbank: Was in Astro/<Sitzung>/darks/ liegt, gehört dazu, ebenso jeder
Master-Dark der Bibliothek (calib.py). Ein Satz hat damit
  * Rohbilder – die brauchen WBPP (PixInsight, Rechner; FITS-Masters nimmt es nicht) und Siril,
  * und/oder einen Master – den brauchen der Live-Stack und Siril, wenn die Rohbilder weg sind.

Passend heißt: gleiche Kamera und ISO, gleiche Zeit (±5 %), und die mittlere Temperatur höchstens dark_tol °C
(Bibliothek, Vorgabe 5) neben der mittleren der Lights. Der Dunkelstrom verdoppelt sich etwa alle 6–8 °C. Unter
mehreren passenden gewinnt, in dieser Reihenfolge:
  1. mindestens GOOD_N Bilder (ein Master aus wenigen Darks bringt sein Rauschen in jedes Light),
  2. die nähere Temperatur (in Stufen von 2 °C),
  3. die eigene Sitzung,
  4. der neuere Satz.
Passt keiner, nimmt die Auswahl notfalls die Darks der Sitzung selbst – sie wurden dafür aufgenommen – und meldet
die Abweichung. Darks fremder Sitzungen mit falscher Temperatur nimmt sie nie.
"""
import os

import calib
import imaging

GOOD_N = 10
GAP, SPAN = 3.0, 10.0          # °C: Lücke, an der ein Satz geteilt wird, und seine größte Spanne


def nominal(exposure):
    """Bulb schwankt ein wenig: 15,03 s → 15 s; 3,2 s bleibt."""
    r = round(exposure) if exposure else 0
    return float(r) if r >= 1 and abs(exposure - r) <= 0.05 * r else exposure


def same_exposure(a, b):
    return abs(a - b) <= max(0.05 * max(a, b), 0.1)


def _median(values):
    v = sorted(x for x in values if x is not None)
    return v[len(v) // 2] if v else None


def _by_temperature(frames):
    """Nach Temperatur teilen: an Lücken ab GAP (z. B. kalt begonnen, warm wiederholt), dann auf höchstens SPAN."""
    known = sorted((f for f in frames if f[1]["temp"] is not None), key=lambda f: f[1]["temp"])
    parts = [[f for f in frames if f[1]["temp"] is None]]
    for f in known:
        if parts[-1] and parts[-1][-1][1]["temp"] is not None and f[1]["temp"] - parts[-1][-1][1]["temp"] < GAP:
            parts[-1].append(f)
        else:
            parts.append([f])
    out = []
    for part in filter(None, parts):
        temps = [m["temp"] for _, m in part if m["temp"] is not None]
        n = int((max(temps) - min(temps)) // (SPAN + 0.01)) + 1 if temps else 1
        step = (max(temps) - min(temps)) / n if temps else 0
        buckets = [[] for _ in range(n)]
        for p, m in part:
            buckets[min(n - 1, int((m["temp"] - min(temps)) / step)) if step else 0].append((p, m))
        out += [sorted(b) for b in buckets if b]         # wieder nach Dateinamen, also nach Zeit
    return out


def group(paths, session=None):
    """Dateien → Sätze. Zu kurze „Darks“ (nur Bias) und JPEGs bleiben draußen."""
    buckets = []                                         # (Kamera, ISO, Zeit, [(Pfad, Metadaten), …])
    for p in sorted(paths):
        if imaging.kind_of(p) != "raw":
            continue
        m = imaging.meta_cached(p)
        exp = m["exposure"]
        if exp and exp < calib.DARK_MIN_EXPOSURE:
            continue
        for model, iso, e, frames in buckets:
            if (model, iso) == (m["model"], m["iso"]) and (same_exposure(e, exp) if e and exp else e == exp):
                frames.append((p, m))
                break
        else:
            buckets.append((m["model"], m["iso"], exp, [(p, m)]))
    out = []
    for model, iso, _, frames in buckets:
        for part in _by_temperature(frames):
            temps = [m["temp"] for _, m in part if m["temp"] is not None]
            out.append({"id": "%s/%s" % (session, os.path.basename(part[0][0])), "session": session, "model": model,
                        "iso": iso, "exposure": nominal(_median(m["exposure"] for _, m in part)),
                        "temp": round(sum(temps) / len(temps), 1) if temps else None,
                        "tmin": min(temps) if temps else None, "tmax": max(temps) if temps else None,
                        "n": len(part), "raw": len(part), "date": part[0][1]["time"], "frames": part, "master": None})
    return out


def master_of(e, s):
    """Ist der Master aus diesem Satz? Ältere Masters nennen ihr erstes Bild nicht – dann zählt dessen Uhrzeit."""
    if e["first"]:
        return e["source"] in (None, s["session"]) and e["first"] in [os.path.basename(p) for p, _ in s["frames"]]
    return e["iso"] == s["iso"] and (e["date"] or "").replace("T", " ") in [m["time"] for _, m in s["frames"]]


def collection(astro_dir, library=None, only=None):
    """Alle Sätze: Rohbilder der Sitzungen (only: nur dieser) mit ihrem Master, dazu Masters ohne Rohbilder."""
    sets = []
    for session in sorted(os.listdir(astro_dir)) if os.path.isdir(astro_dir) else []:
        folder = os.path.join(astro_dir, session, "darks")
        if session == calib.LIBRARY_FOLDER or (only and session != only) or not os.path.isdir(folder):
            continue
        sets += group([os.path.join(folder, f) for f in os.listdir(folder) if not f.startswith(".")], session)
    masters = [e for e in library.list() if e["kind"] == "dark"] if library else []
    for e in sorted(masters, key=lambda e: -(e["n"] or 0)):
        home = next((s for s in sets if master_of(e, s)), None)
        if home and not home["master"]:
            home["master"] = e
        elif not home:
            sets.append({"id": e["id"], "session": e["source"], "model": e["model"], "iso": e["iso"],
                         "exposure": e["exposure"], "temp": e["temp"], "tmin": e["tmin"], "tmax": e["tmax"],
                         "n": e["n"] or 0, "raw": 0, "date": (e["date"] or "").replace("T", " "), "frames": [],
                         "master": e})
    return sets


def files(s):
    return [p for p, _ in s["frames"]]


def master_missing(s):
    """Rohbilder ohne Master, oder er ist aus anderen Bildern (seither welche dazugekommen oder aussortiert)."""
    return s["raw"] >= calib.MIN_FRAMES and (not s["master"] or s["master"]["n"] != s["raw"])


# ---------------------------------------------------------------- Auswahl
def need(metas):
    """Was die Lights verlangen: Kamera, ISO, Zeit und mittlere Temperatur (die Kamera wird unterwegs wärmer)."""
    metas = [m for m in metas if m]
    if not metas:
        return None
    mid = metas[len(metas) // 2]
    iso, exp = mid.get("iso"), mid.get("exposure")
    temps = [m.get("temp") for m in metas if m.get("temp") is not None and m.get("iso") == iso
             and (not exp or not m.get("exposure") or same_exposure(m["exposure"], exp))]
    return {"iso": iso, "exposure": nominal(exp), "model": mid.get("model"), "temp": _median(temps),
            "tmin": min(temps) if temps else None, "tmax": max(temps) if temps else None}


def needed(want):
    """Unter einer Sekunde gibt es kein Wärmesignal, das ein Dark abziehen könnte."""
    return bool(want) and not (want["exposure"] and want["exposure"] < calib.DARK_MIN_EXPOSURE)


def delta(s, want):
    """Temperatur des Satzes minus Lights; None = andere Kamera, ISO oder Zeit, "?" = Temperatur unbekannt.
    Unbekannte Angaben der Lights zählen nicht als Widerspruch."""
    for key in ("model", "iso"):
        if s[key] and want[key] and s[key] != want[key]:
            return None
    if s["exposure"] and want["exposure"] and not same_exposure(s["exposure"], want["exposure"]):
        return None
    return round(s["temp"] - want["temp"], 1) if s["temp"] is not None and want["temp"] is not None else "?"


def select(sets, want, tol, session=None):
    """Passenden Satz wählen (Regeln oben). → {"set", "fits", "delta", "own", "nearest"}: set None = keiner;
    fits False = Notlösung aus der eigenen Sitzung; nearest = nächster Satz gleicher ISO und Zeit, wenn keiner passt."""
    cands = []
    for s in sorted(sets, key=lambda s: s["date"] or "", reverse=True):          # neueste zuerst
        d = delta(s, want) if want else None
        own = bool(s["raw"]) and s["session"] == session
        if d is not None and (own or s["n"] >= calib.MIN_FRAMES):
            cands.append((tol if d == "?" else abs(d), own, s, d))
    res = {"set": None, "fits": False, "delta": None, "own": False, "nearest": None}
    fit = [c for c in cands if c[0] <= tol]
    hit = min(fit, key=lambda c: (not c[2]["raw"], c[2]["n"] < GOOD_N, round(c[0] / 2), not c[1])) if fit else \
        min((c for c in cands if c[1]), key=lambda c: c[0], default=None)
    if hit:
        res.update(set=hit[2], fits=bool(fit), delta=None if hit[3] == "?" else hit[3], own=hit[1])
    if not fit and cands:
        res["nearest"] = min(cands, key=lambda c: c[0])[2]
    return res


# ---------------------------------------------------------------- Texte für die Oberfläche
def _num(x):
    return ("%g" % round(x, 1)).replace(".", ",")


def label(s):
    """„ISO 400 · 15 s · 27 °C“"""
    parts = ["ISO %s" % (s["iso"] or "?")]
    if s["exposure"]:
        parts.append("%s s" % _num(s["exposure"]))
    if s["temp"] is not None:
        parts.append("%d °C" % round(s["temp"]))
    return " · ".join(parts)


def _off(d):
    return "%d °C %s" % (round(abs(d)), "kälter" if d < 0 else "wärmer")


def describe(want, choice, tol):
    """Ein Satz für den Menschen: was passt oder was fehlt."""
    s = choice["set"]
    if not needed(want):
        return "So kurze Belichtungen brauchen keine Darks – Bias genügen."
    if s and choice["fits"]:
        where = "dieser Sitzung" if choice["own"] else (s["session"] or "der Bibliothek")
        text = "Darks passen: %d × %s aus %s" % (s["n"], label(s), where)
        if choice["delta"] is not None:
            text += " (Lights %d °C)" % round(want["temp"])
        if s["n"] < GOOD_N:
            text += ". Nur %d Bilder – ab %d rauscht der Master weniger" % (s["n"], max(GOOD_N, 20))
        return text + "."
    if s:
        return ("Die Darks dieser Sitzung sind %s als die Lights (%d statt %d °C, erlaubt ±%s). Sie werden trotzdem "
                "genommen; passende wären besser." % (_off(choice["delta"]), round(s["temp"]), round(want["temp"]),
                                                      _num(tol)))
    text = "Keine passenden Darks für %s" % label(want)
    if want["temp"] is not None:
        text += " (±%s)" % _num(tol)
    near = choice["nearest"]
    if near and near["temp"] is not None and want["temp"] is not None:
        text += ". Am nächsten: %d °C aus %s, %s" % (round(near["temp"]), near["session"] or "der Bibliothek",
                                                    _off(near["temp"] - want["temp"]))
    return text + ". Hotpixel und Streifen bleiben im Bild."


def public(s):
    """Satz ohne Dateiliste – für die Oberfläche."""
    if not s:
        return None
    return dict({k: v for k, v in s.items() if k not in ("frames", "master")}, label=label(s),
                master=s["master"]["id"] if s["master"] else None, master_missing=master_missing(s))
