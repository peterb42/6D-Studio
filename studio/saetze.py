"""Kalibriersätze: alle Darks, Flats, Bias und Dark-Flats – und welche davon zu welchen Lights passen.

Ein Satz sind Kalibrierbilder mit denselben Aufnahmedaten aus einem Ordner. Es gibt keine eigene Datenbank: Was in
Astro/<Sitzung>/{darks,flats,biases,darkflats}/ liegt, gehört dazu, ebenso jeder Master der Bibliothek (calib.py).
Ein Satz hat damit
  * Rohbilder – die brauchen WBPP (PixInsight, Rechner; FITS-Masters nimmt es nicht) und Siril,
  * und/oder einen Master – den brauchen der Live-Stack und Siril, wenn die Rohbilder weg sind.

Was zusammenpasst, entscheiden allein die Daten der Bilder. In welcher Sitzung ein Satz entstand, spielt keine Rolle:
  Dark       gleiche Kamera, ISO und Zeit (±5 %), mittlere Temperatur höchstens dark_tol °C (Bibliothek, Vorgabe 5)
             neben der mittleren der Lights – der Dunkelstrom verdoppelt sich etwa alle 6–8 °C. Passt keiner, hilft
             notfalls der nächste kältere bis zum Doppelten der Toleranz, mit Hinweis: Er zieht zu wenig ab. Ein zu
             warmer zöge zu viel ab und kommt nie in Frage. Im Live-Stack mit Dark-Optimierung gleicht der Faktor k
             Temperatur und Zeit (0,5- bis 4-fach) aus; dann zählt nur, was am nächsten liegt.
  Flat       gleiche Kamera und Optik; ISO und Zeit sind gleichgültig. Kennt das EXIF Blende und Brennweite, müssen
             sie stimmen. Kennt es keine (Teleskop, manuelles Objektiv), entscheidet der Lichtabfall im Bild
             (lichtabfall.py).
  Bias       gleiche Kamera und ISO.
  Dark-Flat  gehört zu den Flats, nicht zu den Lights: gleiche Kamera und ISO, Zeit ±25 % (Av schwankt).
Unter mehreren passenden gewinnt, in dieser Reihenfolge: Rohbilder vor reinen Masters, mindestens GOOD_N Bilder (ein
Master aus wenigen bringt sein Rauschen in jedes Light), bei Darks die Temperatur (Unterschiede bis NEAR zählen
nicht), dann der zeitlich nächste Satz – Hotpixel und Staub ändern sich mit der Zeit.
Auch Masters, die nur auf dem Rechner liegen (gemeinsame Bibliothek), folgen diesen Regeln: Für den Live-Stack wird
einer angeboten, wenn er deutlich besser passt als alles hier (Bestand.better).
"""
import datetime
import os

import calib
import imaging
import lichtabfall

GOOD_N = 10
GAP, SPAN = 3.0, 10.0          # °C: Lücke, an der ein Satz Darks geteilt wird, und seine größte Spanne
NEAR = 2.0                     # °C: so nah beieinander gelten zwei Sätze Darks als gleich warm
COLD = 2.0                     # × dark_tol: so viel kälter dürfen Darks notfalls sein
PAUSE = 1800.0                 # s: danach beginnt ein neuer Satz Flats – inzwischen kann die Optik gewechselt haben
OLD_FLATS = 30                 # Tage Abstand zu den Lights: ab dann der Hinweis auf gewanderten Staub
FRESHER = 30                   # Tage: so viel näher an den Lights muss ein sonst gleich guter Master des Rechners sein
NEED_SAMPLE = 25               # so viele über die Serie verteilte Lights bestimmen den Bedarf
OPTICS = ("fnumber", "focal", "lens")
KINDS = ("dark", "flat", "bias", "darkflat")
REMOTE = "rechner:"            # davor steht die Kennung eines Masters, der nur auf dem Rechner liegt
NAMES = {"dark": "Darks", "flat": "Flats", "bias": "Bias", "darkflat": "Dark-Flats"}


# ---------------------------------------------------------------- Sätze bilden
def nominal(exposure):
    """Bulb schwankt ein wenig: 15,03 s → 15 s; 3,2 s bleibt."""
    r = round(exposure) if exposure else 0
    return float(r) if r >= 1 and abs(exposure - r) <= 0.05 * r else exposure


def same_exposure(a, b):
    return abs(a - b) <= max(0.05 * max(a, b), 0.1)


def _median(values):
    v = sorted(x for x in values if x is not None)
    return v[len(v) // 2] if v else None


def _clock(text):
    """„2026-12-26 21:40:05“ → Sekunden (nur für Abstände) oder None."""
    try:
        return datetime.datetime.strptime((text or "")[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return None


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


def _by_pause(frames):
    """Flats nach einer langen Pause trennen: Zwei Optiken in einer Nacht sehen im EXIF gleich aus."""
    parts, last = [], None
    for f in sorted(frames, key=lambda f: (f[1]["time"] or "", f[0])):
        t = _clock(f[1]["time"])
        if not parts or (t is not None and last is not None and t - last > PAUSE):
            parts.append([])
        parts[-1].append(f)
        last = last if t is None else t
    return [sorted(p) for p in parts]


def _together(kind, a, b):
    """Gehören zwei Belichtungszeiten in einen Satz? Bias und Flats: immer (WBPP und Siril gleichen Flats an)."""
    if kind in ("bias", "flat") or a == b:
        return True
    if not a or not b:
        return False
    return same_exposure(a, b) if kind == "dark" else abs(a / b - 1) <= 0.1


def group(paths, session=None, kind="dark"):
    """Dateien eines Ordners → Sätze. JPEGs bleiben draußen, zu kurze „Darks“ (nur Bias) und zu lange „Bias“ auch."""
    buckets = []                                         # (Kamera, ISO, Optik …), Zeit, [(Pfad, Metadaten), …]
    for p in sorted(paths):
        if imaging.kind_of(p) != "raw":
            continue
        m = imaging.meta_cached(p)
        exp = m["exposure"]
        if exp and kind in ("dark", "bias") and (exp < calib.DARK_MIN_EXPOSURE) != (kind == "bias"):
            continue
        key = [m["model"], m["iso"]] + ([m[k] for k in OPTICS] if kind == "flat" else [])
        hit = next((b for b in buckets if b[0] == key and _together(kind, b[1], exp)), None)
        if hit:
            hit[2].append((p, m))
        else:
            buckets.append((key, exp, [(p, m)]))
    out = []
    for _, _, frames in buckets:
        for part in _by_temperature(frames) if kind == "dark" else _by_pause(frames) if kind == "flat" else [frames]:
            first, temps = part[0][1], [m["temp"] for _, m in part if m["temp"] is not None]
            out.append({"id": "/".join((str(session), calib.KINDS[kind]["source"], os.path.basename(part[0][0]))),
                        "kind": kind, "session": session, "model": first["model"], "iso": first["iso"],
                        "exposure": nominal(_median(m["exposure"] for _, m in part)),
                        "temp": round(sum(temps) / len(temps), 1) if temps else None,
                        "tmin": min(temps) if temps else None, "tmax": max(temps) if temps else None,
                        "n": len(part), "raw": len(part), "date": first["time"],
                        "fnumber": first["fnumber"], "focal": first["focal"], "lens": first["lens"],
                        "frames": part, "master": None})
    return out


def files(s):
    return [p for p, _ in s["frames"]]


def master_of(e, s):
    """Ist der Master aus diesem Satz? Er nennt sein erstes Bild; weil Kameranamen (IMG_0001) mehrfach vorkommen, muss
    auch der Ordner stimmen – oder die Aufnahmezeit, falls der Ordner umbenannt wurde. Ältere Masters kennen nur sie."""
    timed = e["iso"] == s["iso"] and (e["date"] or "").replace("T", " ") in [m["time"] for _, m in s["frames"]]
    if e["first"]:
        return e["first"] in map(os.path.basename, files(s)) and (e["source"] in (None, s["session"]) or timed)
    return timed


def collection(astro_dir, library=None, kind="dark"):
    """Alle Sätze eines Typs: Rohbilder aller Sitzungen mit ihrem Master, dazu Masters ohne Rohbilder."""
    sets = []
    for session in sorted(os.listdir(astro_dir)) if os.path.isdir(astro_dir) else []:
        folder = os.path.join(astro_dir, session, calib.KINDS[kind]["source"])
        if session == calib.LIBRARY_FOLDER or session.startswith(".") or not os.path.isdir(folder):
            continue
        sets += group([os.path.join(folder, f) for f in os.listdir(folder) if not f.startswith(".")], session, kind)
    masters = [e for e in library.list() if e["kind"] == kind] if library else []
    for e in sorted(masters, key=lambda e: -(e["n"] or 0)):
        home = next((s for s in sets if master_of(e, s)), None)
        if home and not home["master"]:
            home["master"] = e
        elif not home:
            sets.append(_only_master(e))
    return sets


def _only_master(e):
    """Satz, von dem es nur den Master gibt."""
    return dict({k: e[k] for k in ("id", "kind", "model", "iso", "exposure", "temp", "tmin", "tmax") + OPTICS},
                session=e["source"], n=e["n"] or 0, raw=0, frames=[], master=e,
                date=(e["date"] or "").replace("T", " ") or None)


# ---------------------------------------------------------------- Masters auf dem Rechner (gemeinsame Bibliothek)
def same_origin(a, b):
    """Zwei Masters aus demselben Satz – derselbe oder eine andere Fassung (mit mehr oder weniger Bildern gebaut)."""
    return a["id"] == b["id"] or bool(a["first"] and a["date"]) and all(
        a[k] == b[k] for k in ("kind", "model", "iso", "first", "date"))


def covers(have, e):
    """Macht der Master have den Master e überflüssig? Gleicher Satz, und have ist nicht älter gebaut."""
    return same_origin(have, e) and (have["created"] or "") >= (e["created"] or "")


def describe(e):
    """„Darks: 30 × ISO 800 · 30 s · 20 °C vom 26.12.2026“ für einen Master."""
    return "%s: %s" % (NAMES[e["kind"]], _count(_only_master(e)))


def elsewhere(masters, sets, own):
    """Masters des Rechners, die hier fehlen, als Sätze (Kennung mit REMOTE davor). own: Masters hier. Hat dieses Studio
    genug Rohbilder des Satzes, baut es den Master selbst."""
    return [dict(_only_master(e), id=REMOTE + e["id"], remote=True, size=e["size"]) for e in masters
            if not any(m["id"] == e["id"] or covers(m, e) for m in own)
            and not any(s["raw"] >= calib.MIN_FRAMES and master_of(e, s) for s in sets if s["kind"] == e["kind"])]


# ---------------------------------------------------------------- Bedarf der Lights
def need(metas):
    """Was die Lights verlangen: Kamera, ISO, Zeit, mittlere Temperatur (sie ändert sich im Lauf der Nacht), Optik
    und wann sie entstanden sind."""
    metas = [m for m in metas if m]
    if not metas:
        return None
    mid = metas[len(metas) // 2]
    iso, exp = mid.get("iso"), mid.get("exposure")
    temps = [m.get("temp") for m in metas if m.get("temp") is not None and m.get("iso") == iso
             and (not exp or not m.get("exposure") or same_exposure(m["exposure"], exp))]
    return dict({k: mid.get(k) for k in OPTICS}, iso=iso, exposure=nominal(exp), model=mid.get("model"),
                temp=_median(temps), tmin=min(temps) if temps else None, tmax=max(temps) if temps else None,
                time=mid.get("time"))


def need_of(lights):
    """Bedarf einer Serie aus höchstens NEED_SAMPLE bis 2·NEED_SAMPLE verteilten Lights."""
    return need([imaging.meta_cached(p) for p in lights[::max(1, len(lights) // NEED_SAMPLE)]])


def needs_darks(want):
    """Unter einer Sekunde gibt es kein Wärmesignal, das ein Dark abziehen könnte."""
    return bool(want) and not (want["exposure"] and want["exposure"] < calib.DARK_MIN_EXPOSURE)


def _delta(s, want):
    """Temperatur des Satzes minus Lights (°C); None = eine davon unbekannt."""
    return round(s["temp"] - want["temp"], 1) if s["temp"] is not None and want["temp"] is not None else None


def _days(s, when):
    a, b = _clock(s["date"]), _clock(when)
    return (a - b) / 86400 if a is not None and b is not None else float("inf")


def _exposure_class(dark, light, optimize):
    """0 = gleiche Zeit (oder unbekannt), 1/2 = längere/kürzere Darks (nur mit Optimierung), None = passt nicht."""
    if not dark or not light or same_exposure(dark, light):
        return 0
    if optimize and 1 < dark / light <= 4:
        return 1
    return 2 if optimize and 0.5 <= dark / light < 1 else None


# ---------------------------------------------------------------- Auswahl
class Bestand:
    """Alle Sätze einer Ablage, je Typ einmal gelesen, und die Auswahl daraus. cache: Ordner für die Messwerte des
    Lichtabfalls. live=True: Auswahl für den Live-Stack – er braucht Masters, keine Rohbilder.

    Eine Auswahl ist {"kind", "set": Satz oder None, "fits": True, None = nicht prüfbar, False = nichts oder nur
    eine Notlösung, "delta": °C, "rest": Lichtabfall, "nearest": nächster unpassender Satz, "text": ein Satz dazu,
    "optional": geht auch ohne}."""

    def __init__(self, astro_dir, library=None, cache=None, sets=None):
        """sets: fertige Sätze je Typ statt derer in der Ablage."""
        self.astro_dir, self.library, self.cache = astro_dir, library, cache
        self.tol = library.dark_tol if library else calib.DARK_TOL
        self._sets, self._looks, self._skies = dict(sets or {}), {}, {}

    def sets(self, kind):
        if kind not in self._sets:
            self._sets[kind] = collection(self.astro_dir, self.library, kind)
        return self._sets[kind]

    def find(self, sid):
        """Satz nach seiner Kennung oder der seines Masters."""
        return next((s for k in KINDS for s in self.sets(k)
                     if s["id"] == sid or (s["master"] and s["master"]["id"] == sid)), None)

    def _usable(self, kind, want, shape=None):
        for s in self.sets(kind):
            if s["n"] < calib.MIN_FRAMES or (shape and s["master"]
                                             and (s["master"]["h"], s["master"]["w"]) != tuple(shape)):
                continue
            keys = ("model",) if kind == "flat" else ("model", "iso")
            if not any(s[k] and want.get(k) and s[k] != want[k] for k in keys):     # unbekannt ist kein Widerspruch
                yield s

    def _best(self, sets, when, live=False):
        return min(sets, default=None, key=lambda s: (not live and not s["raw"], s["n"] < GOOD_N,
                                                      live and self.stale(s), abs(_days(s, when))))

    # ---------- je Typ
    def dark(self, want, live=False, optimize=False, shape=None):
        cands = []                                       # (Klasse der Zeit, Abstand der Temperatur, Satz)
        for s in self._usable("dark", want, shape):
            cls = _exposure_class(s["exposure"], want["exposure"], optimize)
            if cls is not None:
                cands.append((cls, _delta(s, want), s))

        def off(c):
            return self.tol if c[1] is None else abs(c[1])        # unbekannte Temperatur: passt, aber zuletzt

        def tier(c):
            return c[0], not live and not c[2]["raw"], c[2]["n"] < GOOD_N
        fit, hit = [c for c in cands if optimize or off(c) <= self.tol], None
        if fit:
            top = min(tier(c) for c in fit)
            same = [c for c in fit if tier(c) == top]
            near = min(off(c) for c in same) + NEAR
            hit = min((c for c in same if off(c) <= near),
                      key=lambda c: (live and self.stale(c[2]), abs(_days(c[2], want["time"]))))
        else:
            cold = [c for c in cands if c[1] is not None and -COLD * self.tol <= c[1] < 0]
            hit = max(cold, key=lambda c: c[1], default=None)
        res = {"kind": "dark", "set": hit and hit[2], "fits": bool(fit), "delta": hit and hit[1], "rest": None,
               "nearest": min(cands, key=off)[2] if cands and not fit else None, "optional": not needs_darks(want)}
        return dict(res, text=self._dark_text(want, res, optimize))

    def look(self, s):
        """Lichtabfall und Helligkeit eines Satzes Flats (gemessen, sonst aus dem Kopf des Masters) oder None."""
        if s["id"] not in self._looks:
            look = lichtabfall.flat(files(s), self.cache) if s["raw"] else None
            if look is None and s["master"] and self.library:
                look = lichtabfall.master(self.library.path(s["master"]["id"]), s["master"]["level"])
            self._looks[s["id"]] = look
        return self._looks[s["id"]]

    def flats(self, want, lights, live=False, shape=None):
        """Alle Flats der Kamera mit Urteil, die besten zuerst → [{"set", "fits", "rest", "why"}, …].
        lights: Dateien der Serie – an ihrem Himmel wird gemessen, wenn das EXIF keine Optik kennt."""
        out = []
        for s in self._usable("flat", want, shape):
            wrong = calib.optics_mismatch(want, s)[0] or any((s[k] is None) != (want[k] is None) for k in OPTICS)
            fits, rest = False, None
            if wrong:                                    # nur eine Seite kennt ihre Optik: auch eine andere
                why = "andere Optik (%s statt %s)" % (calib.optics_label(s), calib.optics_label(want))
            elif s["fnumber"] and s["focal"]:
                fits, why = True, "gleiche Optik"
            else:
                key, look = tuple(lights), self.look(s)
                if look and key not in self._skies:
                    self._skies[key] = lichtabfall.lights(lights, self.cache)
                rest = lichtabfall.rest(self._skies[key], look["map"]) if look else None
                fits = None if rest is None else abs(rest) <= lichtabfall.LIMIT
                why = ("ob sie zur Optik gehören, ist am Himmel der Lights nicht messbar" if fits is None else
                       "Lichtabfall wie bei den Lights, Rest %d %%" % round(100 * abs(rest)) if fits else
                       "andere Optik, es blieben %d %% Lichtabfall übrig" % round(100 * abs(rest)))
            out.append({"set": s, "fits": fits, "rest": rest, "why": why})
        return sorted(out, key=lambda o: ({True: 0, None: 1, False: 2}[o["fits"]], not live and not o["set"]["raw"],
                                          o["set"]["n"] < GOOD_N, abs(_days(o["set"], want["time"]))))

    def flat(self, want, lights, live=False, shape=None):
        offers = self.flats(want, lights, live, shape)
        hit = offers[0] if offers and offers[0]["fits"] is not False else None
        return {"kind": "flat", "set": hit and hit["set"], "fits": hit["fits"] if hit else False, "delta": None,
                "rest": hit and hit["rest"], "nearest": None, "text": self.flat_text(want, hit, offers)}

    def bias(self, want, live=False, shape=None):
        s = self._best(self._usable("bias", want, shape), want["time"], live)
        text = ("Bias passen: %s." % _count(s) if s else "Keine Bias mit ISO %s." % (want["iso"] or "?"))
        return {"kind": "bias", "set": s, "fits": bool(s), "delta": None, "rest": None, "nearest": None, "text": text,
                "optional": True}

    def remote(self, kind, masters):
        """Masters des Rechners, die hier fehlen, als Sätze."""
        return elsewhere([e for e in masters if e["kind"] == kind], self.sets(kind),
                         self.library.list() if self.library else [])

    def better(self, kind, want, masters, shape=None, optimize=False):
        """Ein Master-Bias oder -Dark des Rechners, der für den Live-Stack deutlich besser passt als alles hier →
        Auswahl wie dark() und bias(), dazu "instead" (Satz hier, den er ablöst), oder None. Für kleine Unterschiede,
        etwa ein paar Tage näher an den Lights, lohnt es nicht, alle Lights neu zu stapeln."""
        there = self.remote(kind, masters)
        if not there or (kind == "dark" and not needs_darks(want)):
            return None

        def ask(b):
            return b.dark(want, True, optimize, shape) if kind == "dark" else b.bias(want, True, shape)
        c, mine = ask(Bestand(self.astro_dir, self.library, self.cache, {kind: self.sets(kind) + there})), ask(self)
        s, own = c["set"], mine["set"] if mine["fits"] else None
        if not s or not s.get("remote") or not c["fits"]:
            return None
        if own:
            gains = [own["n"] < GOOD_N <= s["n"], abs(_days(own, want["time"])) - abs(_days(s, want["time"])) > FRESHER]
            if kind == "dark":
                def off(d):
                    return self.tol if d is None else abs(d)
                gains += [_exposure_class(s["exposure"], want["exposure"], optimize)
                          < _exposure_class(own["exposure"], want["exposure"], optimize),
                          off(mine["delta"]) - off(c["delta"]) > NEAR]
            if not any(gains):
                return None
        return dict(c, instead=own)

    def darkflat(self, flat, live=False, shape=None):
        """Dark-Flats zu einem Satz Flats (None: ohne Flats braucht es keine)."""
        res = {"kind": "darkflat", "set": None, "fits": False, "delta": None, "rest": None, "nearest": None,
               "optional": True}
        if not flat:
            return dict(res, text="")
        fit = [s for s in self._usable("darkflat", dict(flat, time=flat["date"]), shape)
               if not s["exposure"] or not flat["exposure"]
               or abs(s["exposure"] / flat["exposure"] - 1) <= calib.DARKFLAT_TOL]
        s = self._best(fit, flat["date"], live)
        text = ("Dark-Flats passen zu den Flats: %s." % _count(s) if s else
                "Keine Dark-Flats für Flats mit %s – bei Zeiten unter 1 s geht es auch ohne." % label(flat))
        return dict(res, set=s, fits=bool(s), text=text)

    def choose(self, lights):
        """Alles für eine Serie Lights → {"need": Bedarf, "dark"/"flat"/"bias"/"darkflat": Auswahl}."""
        want = need_of(lights)
        if not want:
            return {"need": None}
        flat = self.flat(want, lights)
        res = {"need": want, "dark": self.dark(want), "flat": flat, "bias": self.bias(want),
               "darkflat": self.darkflat(flat["set"])}
        if not res["bias"]["set"]:
            res["bias"]["text"] += (" Es geht ohne: Die Darks enthalten den Offset schon." if res["dark"]["set"]
                                    else " Als Offset dient der Schwarzwert der Kamera.")
        return res

    # ---------- Masters
    def flat_cal(self, flat):
        """Was von Flats abgezogen wird: Dark-Flats, sonst Bias gleicher ISO, sonst (None) der Schwarzwert. Eine andere
        Bildgröße (mRAW, sRAW) scheidet aus – bekannt ist sie, sobald beide einen Master haben."""
        e = flat["master"]
        shape = (e["h"], e["w"]) if e else None
        return (self.darkflat(flat, True, shape)["set"]
                or self.bias(dict(flat, time=flat["date"]), True, shape)["set"])

    def stale(self, s):
        """Rohbilder ohne aktuellen Master: er fehlt, ist aus anderen Bildern (seither welche dazugekommen oder
        aussortiert), oder für Flats gibt es inzwischen Dark-Flats bzw. Bias."""
        if s["raw"] < calib.MIN_FRAMES:
            return False
        e = s["master"]
        if not e or e["n"] != s["raw"]:
            return True
        if s["kind"] != "flat":
            return False
        order = ("bias", "darkflat")
        cal = self.flat_cal(s)
        used = next((i for i, k in enumerate(order) if (e["flatcal"] or "").startswith(calib.KINDS[k]["prefix"] + "_")),
                    -1)
        return bool(cal) and order.index(cal["kind"]) > used

    def master(self, s, report=None, log=print):
        """Master eines Satzes; fehlt er oder ist er überholt, wird er gebaut – für Flats zuerst der, der von ihnen
        abgezogen wird. report(Satz, Phase, fertig, gesamt). → Eintrag der Bibliothek"""
        if not self.stale(s):
            return s["master"]
        cal = self.flat_cal(s) if s["kind"] == "flat" else None
        cal = self.master(cal, report, log) if cal else None
        old = [e["id"] for e in self.library.list() if e["kind"] == s["kind"] and master_of(e, s)]
        s["master"] = calib.build_master(self.library, s["kind"], s["frames"],
                                         report and (lambda *a: report(s, *a)), log, s["exposure"], s["session"],
                                         cal, old)
        return s["master"]

    # ---------- Texte
    def _dark_text(self, want, c, optimize):
        s, d = c["set"], c["delta"]
        if not needs_darks(want):
            return "So kurze Belichtungen brauchen keine Darks – Bias genügen."
        if s and c["fits"]:
            text = "Darks passen: %s" % _count(s)
            if d is not None:
                text += " (Lights %d °C)" % round(want["temp"])
            if optimize and (not same_exposure(s["exposure"] or 0, want["exposure"] or 0)
                             or d is not None and abs(d) > self.tol):
                text += ", die Dark-Optimierung gleicht den Unterschied aus"
            if s["n"] < GOOD_N:
                text += ". Nur %d Bilder – ab 20 rauscht der Master weniger" % s["n"]
            return text + "."
        if s:
            return ("Die Darks sind %s als die Lights (%d statt %d °C, erlaubt ±%s): %s. Besser als keine, passende "
                    "wären besser." % (_off(d), round(s["temp"]), round(want["temp"]), _num(self.tol), _count(s)))
        text = "Keine passenden Darks für %s" % label(dict(want, kind="dark"))
        if want["temp"] is not None:
            text += " (±%s)" % _num(self.tol)
        near = c["nearest"]
        if near and near["temp"] is not None and want["temp"] is not None:
            text += ". Am nächsten: %d °C%s, %s" % (round(near["temp"]), _from(near), _off(near["temp"] - want["temp"]))
        return text + ". Hotpixel und Streifen bleiben im Bild."

    def flat_text(self, want, hit, offers):
        if not hit:
            others = [_day(d) for d in sorted({(o["set"]["date"] or "")[:10] for o in offers} - {""})]
            return "%s Dunkle Ecken und Staubflecken bleiben im Bild." % (
                "Keine passenden Flats – die vorhandenen%s gehören zu einer anderen Optik." % (
                    " (%s)" % ", ".join(others[-3:]) if others else "") if offers else "Noch keine Flats vorhanden.")
        s, look = hit["set"], self._looks.get(hit["set"]["id"])
        text = "Flats%s: %s, %s." % (" passen" if hit["fits"] else "", _count(s), hit["why"])
        days = _days(s, want["time"])
        if OLD_FLATS <= abs(days) < float("inf"):
            text += " Sie entstanden %d Tage %s den Lights – Staub kann gewandert sein." % (
                round(abs(days)), "nach" if days > 0 else "vor")
        level = look["level"] if look else s["master"]["level"] if s["master"] else None
        if level is not None and not calib.FLAT_LEVEL[0] <= level <= calib.FLAT_LEVEL[1]:
            text += " Mit %d %% Helligkeit sind sie %s belichtet (ideal 30–60 %%)." % (
                round(100 * level), "zu dunkel" if level < calib.FLAT_LEVEL[0] else "zu hell")
        return text


# ---------------------------------------------------------------- Masters für den Live-Stack
class Finder:
    """Wählt für den Live-Stack und liefert Masters. build(bestand, satz) baut einen fehlenden – das Studio zeigt dabei
    den Fortschritt. remote() liefert die Masters auf dem Rechner (leer, wenn er nicht antwortet); sie werden nur
    angeboten, nie von selbst geholt."""

    def __init__(self, astro_dir, library, cache=None, build=None, log=print, remote=None):
        self.astro_dir, self.library, self.cache, self.remote = astro_dir, library, cache, remote
        self.build = build or (lambda bestand, s: bestand.master(s, log=log))

    def bestand(self):
        return Bestand(self.astro_dir, self.library, self.cache)

    def _entry(self, b, s):
        return self.build(b, s) if b.stale(s) else s["master"]

    def pick(self, kind, meta, lights, shape=None, optimize=False):
        """Automatische Wahl → (Eintrag der Bibliothek oder None, Text dazu)."""
        b, want = self.bestand(), need([meta])
        if kind == "dark":
            c = b.dark(want, True, optimize, shape)
        else:
            c = b.bias(want, True, shape) if kind == "bias" else b.flat(want, lights, True, shape)
        return self._entry(b, c["set"]) if c["set"] else None, c["text"]

    def get(self, sid):
        """Master eines bestimmten Satzes (Kennung des Satzes oder seines Masters) → wie pick()."""
        b = self.bestand()
        s = b.find(sid)
        return (self._entry(b, s), "%s gewählt: %s." % (NAMES[s["kind"]], _count(s))) if s else (None, "")

    def offers(self, kinds, meta, lights, shape=None, optimize=False, shared=()):
        """Angebote für die Oberfläche: Flats, die passen oder nicht prüfbar sind, die besten zuerst, und passende
        Darks → (Sätze mit "fits", "rest" und "text", Text, falls kein Flat passt). shared: Typen, für die auch die
        Masters auf dem Rechner zählen – diese Angebote haben "remote" und muss das Studio erst holen."""
        b, want, found, text = self.bestand(), need([meta]), [], ""
        if "dark" in kinds:
            c = b.dark(want, True, optimize, shape)
            if c["set"] and c["fits"]:
                found.append(dict(public(c["set"], b), fits=True, rest=None, text=c["text"]))
        if "flat" in kinds:
            flats = b.flats(want, lights, True, shape)
            good = [o for o in flats if o["fits"] is not False]
            found += [dict(public(o["set"], b), fits=o["fits"], rest=o["rest"], text=b.flat_text(want, o, flats))
                      for o in good]
            text = "" if good else b.flat_text(want, None, flats)
        masters = self.remote() if shared and self.remote else []
        for kind in shared if masters else ():
            c = b.better(kind, want, masters, shape, optimize)
            if c:
                found.append(dict(public(c["set"], b), fits=True, rest=None, text=c["text"],
                                  instead=c["instead"] and _count(c["instead"])))
        return found, text


# ---------------------------------------------------------------- Texte für die Oberfläche
def _num(x):
    return ("%g" % round(x, 1)).replace(".", ",")


def _off(d):
    return "%d °C %s" % (round(abs(d)), "kälter" if d < 0 else "wärmer")


def _day(text):
    """„2026-12-26 …“ → „26.12.2026“ oder None."""
    d = (text or "")[:10].split("-")
    return ".".join(reversed(d)) if len(d) == 3 else None


def _from(s):
    return " vom %s" % _day(s["date"]) if _day(s["date"]) else ""


def _count(s):
    """„30 × ISO 800 · 30 s · 20 °C vom 26.12.2026“"""
    return "%d × %s%s" % (s["n"], label(s), _from(s))


def label(s):
    """„ISO 400 · 15 s · 27 °C“, Flats mit Optik statt Temperatur, soweit bekannt."""
    parts, exp, kind = ["ISO %s" % (s["iso"] or "?")], s["exposure"], s.get("kind", "dark")
    if exp and kind != "bias":
        parts.append("%s s" % _num(exp) if exp >= 0.3 else "1/%d s" % round(1 / exp))
    if kind == "dark" and s["temp"] is not None:
        parts.append("%d °C" % round(s["temp"]))
    if kind == "flat" and (s["focal"] or s["fnumber"]):
        parts.append(calib.optics_label(s))
    return " · ".join(parts)


def public(s, bestand):
    """Satz ohne Dateiliste – für die Oberfläche."""
    if not s:
        return None
    look = bestand._looks.get(s["id"]) or s["master"] or {}
    return dict({k: v for k, v in s.items() if k not in ("frames", "master")}, label=label(s), day=_day(s["date"]),
                master=s["master"]["id"] if s["master"] else None, stale=bestand.stale(s),
                level=look.get("level"), vignette=look.get("vignette"))


def public_need(want):
    return dict(want, label=label(dict(want, kind="dark")), needs_darks=needs_darks(want)) if want else None


def public_choice(c, bestand):
    """Auswahl für die Oberfläche. state: „ok“, „warn“ = fehlt dem Bild, „info“ = fehlt, geht aber auch ohne."""
    return dict(c, set=public(c["set"], bestand), nearest=public(c["nearest"], bestand),
                state="ok" if c["fits"] and c["set"] else "info" if c.get("optional") else "warn")
