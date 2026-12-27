"""Kalibriersätze (studio/saetze.py) und Lichtabfall (studio/lichtabfall.py): Darks, Flats, Bias und Dark-Flats aller
Sitzungen zu Sätzen ordnen und nur nach den Daten der Bilder wählen – zum Stapeln und für den Live-Stack.

Ausführen:  .venv/bin/python -m unittest tests.test_saetze -v
"""
import datetime
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "studio"), os.path.join(ROOT, "sim")]

import calib  # noqa: E402
import gallery  # noqa: E402
import imaging  # noqa: E402
import lichtabfall  # noqa: E402
import saetze  # noqa: E402
import sim6d as sim  # noqa: E402

np = imaging.np
KAMERA = "Canon EOS 6D"
FOLDER = {k: calib.KINDS[k]["source"] for k in saetze.KINDS}
FOLDER["light"] = "lights"
VORGABE = {"light": (800, 30.0), "dark": (800, 30.0), "flat": (100, 0.05), "bias": (800, 1 / 4000),
           "darkflat": (100, 0.05)}


def still(*a):
    pass


class Fall(unittest.TestCase):
    """Leere Dateien in einem Fotoordner: Metadaten und Lichtabfall gibt der Test vor."""

    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="6d-saetze-test-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.astro = os.path.join(self.out, "Astro")
        self.metas, self.ecken, self.nr = {}, {}, 0         # Dateiname → Metadaten bzw. Ecken gegen Mitte (−0,4)
        self.ersetze(imaging, "meta_cached", lambda p: self.metas[os.path.basename(p)])
        self.ersetze(lichtabfall, "_cached", lambda p, cache: self.messwert(self.ecken.get(os.path.basename(p))))

    def ersetze(self, mod, name, new):
        self.addCleanup(setattr, mod, name, getattr(mod, name))
        setattr(mod, name, new)

    @staticmethod
    def messwert(ecke, hell=0.4):
        if ecke is None:
            return None
        rows, cols = lichtabfall.GRID
        y, x = np.mgrid[0:rows, 0:cols]
        r2 = ((x + 0.5 - cols / 2) ** 2 + (y + 0.5 - rows / 2) ** 2) / (rows ** 2 + cols ** 2) * 4
        return np.concatenate([[hell], (500 * (1 + ecke * r2)).ravel()])

    def serie(self, kind, session, n=20, start="2026-12-20 22:00", temps=None, ecke=None, **kw):
        """n Aufnahmen im Abstand von 35 s → Pfade."""
        folder, out = os.path.join(self.astro, session, FOLDER[kind]), []
        os.makedirs(folder, exist_ok=True)
        t = datetime.datetime.strptime(start, "%Y-%m-%d %H:%M")
        for i in range(n):
            self.nr += 1
            name = "%s_%04d.CR2" % (kind.upper(), self.nr)
            iso, exposure = VORGABE[kind]
            m = {"iso": iso, "exposure": exposure, "temp": 20.0, "model": KAMERA, "fnumber": None, "focal": None,
                 "lens": None, "time": str(t + datetime.timedelta(seconds=35 * i))}
            m.update(kw, **({"temp": temps[i]} if temps else {}))
            self.metas[name], self.ecken[name] = m, ecke
            out.append(os.path.join(folder, name))
            open(out[-1], "w").close()
        return out

    def bestand(self, tol=5.0):
        b = saetze.Bestand(self.astro)
        b.tol = tol
        return b

    def bedarf(self, **kw):
        want = {"iso": 800, "exposure": 30.0, "temp": 20.0, "model": KAMERA, "time": "2026-12-26 21:00:00"}
        return saetze.need([dict(want, **kw)])


class TestSaetze(Fall):
    def satz(self, kind="dark", **kw):
        return saetze.group(self.serie(kind, "a", **kw), "a", kind)

    def test_nach_iso_und_zeit(self):
        files = self.serie("dark", "a", 5) + self.serie("dark", "a", 4, iso=1600) + self.serie("dark", "a", 3,
                                                                                               exposure=3.2)
        files += self.serie("dark", "a", 6, exposure=1 / 4000)                       # nur Bias, kein Dark
        sets = saetze.group(files + ["/x/a/darks/DARK_0001.JPG"], "a")
        self.assertEqual(sorted((s["iso"], s["exposure"], s["n"]) for s in sets),
                         [(800, 3.2, 3), (800, 30.0, 5), (1600, 30.0, 4)])
        self.assertEqual(saetze.group(self.serie("bias", "a", 3, exposure=30.0), "a", "bias"), [])     # kein Bias

    def test_bulb_zeiten_schwanken(self):
        files = [f for e in (15.03, 14.98, 15.1) for f in self.serie("dark", "a", 1, exposure=e)]
        self.assertEqual([(s["exposure"], s["n"]) for s in saetze.group(files, "a")], [(15.0, 3)])

    def test_kalt_begonnen_und_warm_wiederholt(self):
        """Zwei Anläufe in einer Nacht dürfen sich nicht zu einer falschen Mitteltemperatur vermischen."""
        sets = self.satz(n=8, temps=[12, 12, 13, 13, 25, 26, 26, 27])
        self.assertEqual([(s["tmin"], s["tmax"], s["n"]) for s in sets], [(12, 13, 4), (25, 27, 4)])

    def test_spanne_hoechstens_zehn_grad(self):
        self.assertEqual([s["n"] for s in self.satz(n=10, temps=list(range(21, 31)))], [10])     # wie M42: 21–30 °C
        two = self.satz(n=21, temps=list(range(10, 31)))
        self.assertTrue(len(two) >= 2 and all(s["tmax"] - s["tmin"] <= saetze.SPAN for s in two))
        self.assertEqual(sum(s["n"] for s in two), 21)
        self.assertIsNone(self.satz(n=3, temp=None)[0]["temp"])

    def test_flats_nach_optik_und_pause_nicht_nach_der_zeit(self):
        """Av schwankt in der Zeit; nach einer langen Pause kann eine andere Optik an der Kamera sein."""
        files = self.serie("flat", "a", 4, "2026-12-20 18:00", exposure=0.05)
        files += self.serie("flat", "a", 3, "2026-12-20 18:05", exposure=0.02)
        files += self.serie("flat", "a", 5, "2026-12-20 20:00")
        files += self.serie("flat", "a", 6, "2026-12-20 20:05", fnumber=4.0, focal=24.0)
        self.assertEqual(sorted(s["n"] for s in saetze.group(files, "a", "flat")), [5, 6, 7])

    def test_bedarf_ist_die_mittlere_temperatur_der_lights(self):
        lights = self.serie("light", "a", 5, temps=[22, 24, 27, 29, 30]) + self.serie("light", "a", 1, iso=100, temp=5)
        want = saetze.need_of(lights)
        self.assertEqual((want["iso"], want["exposure"], want["temp"], want["tmin"]), (800, 30.0, 27, 22))
        self.assertTrue(saetze.needs_darks(want))
        self.assertFalse(saetze.needs_darks(dict(want, exposure=1 / 60)))
        self.assertIsNone(saetze.need([]))


class TestDarks(Fall):
    def wahl(self, tol=5.0, live=False, optimize=False, **want):
        return self.bestand(tol).dark(self.bedarf(**want), live, optimize)

    def test_kamera_iso_und_zeit_muessen_stimmen(self):
        for i, kw in enumerate(({"iso": 1600}, {"exposure": 60.0}, {"exposure": 27.0}, {"model": "Canon EOS 5D"})):
            self.serie("dark", "alt%d" % i, **kw)
        c = self.wahl()
        self.assertEqual((c["set"], c["nearest"], c["fits"]), (None, None, False))

    def test_die_sitzung_spielt_keine_rolle(self):
        """Lights und eigene Darks in „heute“: Es gewinnen trotzdem die fremden, wenn sie besser passen."""
        self.serie("dark", "heute", start="2026-12-26 23:00", temp=24.5)
        fremd = self.serie("dark", "2026-01-01_Irgendwas", start="2026-01-01 23:00", temp=20.0)
        self.assertEqual(saetze.files(self.wahl()["set"]), fremd)
        ordner = os.path.join(self.astro, "2026-01-01_Irgendwas")            # nur umbenannt: dieselbe Wahl
        os.rename(ordner, os.path.join(self.astro, "Ganz anders"))
        self.assertEqual(self.wahl()["set"]["session"], "Ganz anders")

    def test_erst_die_temperatur_dann_der_zeitliche_abstand(self):
        self.serie("dark", "a", start="2026-12-25 21:00", temp=23.5)
        self.serie("dark", "b", start="2026-12-10 21:00", temp=21.0)
        self.assertEqual(self.wahl()["set"]["session"], "b")
        self.serie("dark", "c", start="2026-12-20 21:00", temp=19.0)         # fast gleich warm, aber neuer
        self.assertEqual(self.wahl()["set"]["session"], "c")
        self.serie("dark", "d", start="2026-12-28 21:00", temp=20.0)         # auch später entstandene zählen
        self.assertEqual(self.wahl()["set"]["session"], "d")

    def test_temperatur_innerhalb_der_toleranz(self):
        self.serie("dark", "alt", temp=25.0)
        self.assertTrue(self.wahl()["fits"])
        c = self.wahl(temp=19.0)                                             # 6 °C zu warm: nie, auch nicht zur Not
        self.assertEqual((c["set"], c["fits"], c["nearest"]["session"]), (None, False, "alt"))
        self.assertTrue(self.wahl(tol=8.0, temp=19.0)["fits"])

    def test_notloesung_zu_kalte_darks_egal_woher(self):
        self.serie("dark", "fremd", temp=27.0)
        c = self.wahl(temp=36.0)                                             # 9 °C kälter: besser als nichts
        self.assertEqual((c["set"]["session"], c["fits"], c["delta"]), ("fremd", False, -9.0))
        self.assertIn("9 °C kälter als die Lights (27 statt 36 °C, erlaubt ±5)", c["text"])
        self.assertEqual(saetze.public_choice(c, self.bestand())["state"], "warn")
        c = self.wahl(temp=38.0)                                             # 11 °C: mehr als das Doppelte
        self.assertIsNone(c["set"])
        self.assertIn("Am nächsten: 27 °C vom 20.12.2026, 11 °C kälter", c["text"])

    def test_wenige_bilder_nur_wenn_nichts_besseres_passt(self):
        self.serie("dark", "wenig", n=4)
        self.serie("dark", "zwei", n=2)                                      # unter 3 gibt es keinen Master
        c = self.wahl()
        self.assertEqual(c["set"]["session"], "wenig")
        self.assertIn("Nur 4 Bilder", c["text"])
        self.serie("dark", "viel", temp=23.0)
        self.assertEqual(self.wahl()["set"]["session"], "viel")

    def test_unbekannte_temperatur_passt_aber_zuletzt(self):
        self.serie("dark", "ohne", temp=None)
        self.assertTrue(self.wahl()["fits"])
        self.serie("dark", "mit", temp=22.0)
        self.assertEqual(self.wahl()["set"]["session"], "mit")

    def test_live_stack_gleicht_zeit_und_temperatur_aus(self):
        self.serie("dark", "a", exposure=60.0, temp=10.0)
        self.assertIsNone(self.wahl(live=True)["set"])
        c = self.wahl(live=True, optimize=True)
        self.assertTrue(c["fits"])
        self.assertIn("Dark-Optimierung gleicht den Unterschied aus", c["text"])
        self.serie("dark", "b", temp=8.0)                                    # gleiche Zeit geht vor
        self.assertEqual(self.wahl(live=True, optimize=True)["set"]["session"], "b")
        self.assertIsNone(self.wahl(live=True, optimize=True, exposure=200.0)["set"])     # k müsste > 2 sein

    def test_belichtungsklassen(self):
        self.assertEqual(saetze._exposure_class(30, 30.4, False), 0)
        self.assertIsNone(saetze._exposure_class(60, 30, False))             # ohne Optimierung nur gleiche Zeit
        self.assertEqual(saetze._exposure_class(60, 30, True), 1)
        self.assertEqual(saetze._exposure_class(20, 30, True), 2)
        self.assertIsNone(saetze._exposure_class(10, 30, True))

    def test_texte(self):
        self.serie("dark", "alt", exposure=3.2, temp=21.0)
        c = self.wahl(exposure=3.2)
        self.assertEqual(c["text"], "Darks passen: 20 × ISO 800 · 3,2 s · 21 °C vom 20.12.2026 (Lights 20 °C).")
        self.assertIn("brauchen keine Darks", self.wahl(exposure=1 / 60)["text"])
        self.assertIn("Keine passenden Darks für ISO 1600 · 30 s · 20 °C", self.wahl(iso=1600)["text"])


class TestFlatsBiasDarkflats(Fall):
    TELESKOP, SAMYANG = -0.42, -0.08                      # Lichtabfall wie an den echten Optiken

    def flats(self, ecke=TELESKOP, live=False, **want):
        lights = self.serie("light", "lights", 8, "2026-12-26 21:00", ecke=ecke, **want)
        b = self.bestand()
        return b.flat(saetze.need_of(lights), lights, live), b.flats(saetze.need_of(lights), lights, live)

    def test_bekannte_optik_iso_und_zeit_gleichgueltig(self):
        self.serie("flat", "f4_alt", start="2026-11-01 08:00", fnumber=4.0, focal=24.0)
        self.serie("flat", "f4", start="2026-12-01 08:00", iso=400, exposure=0.01, fnumber=4.0, focal=24.0)
        self.serie("flat", "f28", start="2026-12-26 08:00", fnumber=2.8, focal=24.0)
        self.serie("flat", "teleskop", start="2026-12-26 09:00", ecke=self.TELESKOP)
        c, alle = self.flats(fnumber=4.0, focal=24.0)
        self.assertEqual((c["set"]["session"], c["fits"], len(alle)), ("f4", True, 4))
        self.assertIn("gleiche Optik", c["text"])
        self.assertEqual(self.flats(fnumber=8.0, focal=24.0)[0]["set"], None)      # andere Blende
        self.assertEqual(self.flats(fnumber=4.0, focal=35.0)[0]["set"], None)      # andere Brennweite

    @unittest.skipUnless(np is not None and imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_ohne_exif_entscheidet_der_lichtabfall(self):
        """Teleskop und manuelles Objektiv sehen im EXIF gleich aus – der zeitlich nächste Satz wäre hier falsch."""
        self.serie("flat", "samyang", start="2026-12-26 23:00", ecke=self.SAMYANG)
        self.serie("flat", "teleskop_alt", start="2026-12-16 23:00", ecke=self.TELESKOP)
        c, alle = self.flats()
        self.assertEqual((c["set"]["session"], c["fits"]), ("teleskop_alt", True))
        self.assertLess(abs(c["rest"]), 0.02)
        self.assertGreater(abs(alle[-1]["rest"]), lichtabfall.LIMIT)
        self.assertIn("es blieben", alle[-1]["why"])
        self.serie("flat", "teleskop", start="2026-12-25 23:00", ecke=self.TELESKOP - 0.03)      # passt auch, neuer
        self.assertEqual(self.flats()[0]["set"]["session"], "teleskop")
        c, _ = self.flats(ecke=-0.25)                                              # dritte Optik: keiner passt
        self.assertEqual((c["set"], c["fits"]), (None, False))
        self.assertIn("gehören zu einer anderen Optik", c["text"])

    @unittest.skipUnless(np is not None and imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_himmel_nicht_messbar(self):
        self.serie("flat", "a", ecke=self.TELESKOP)
        c, _ = self.flats(ecke=None)
        self.assertEqual((c["set"]["session"], c["fits"]), ("a", None))
        self.assertEqual(saetze.public_choice(c, self.bestand())["state"], "warn")       # benutzt, aber mit Hinweis

    def test_flats_mit_optik_passen_nicht_zu_lights_ohne(self):
        self.serie("flat", "a", fnumber=4.0, focal=24.0, ecke=self.TELESKOP)
        self.assertIsNone(self.flats()[0]["set"])

    def test_alte_flats_mit_hinweis_auf_staub(self):
        self.serie("flat", "a", start="2026-10-01 08:00", fnumber=4.0, focal=24.0)
        self.assertIn("87 Tage vor den Lights – Staub", self.flats(fnumber=4.0, focal=24.0)[0]["text"])
        self.assertIn("Noch keine Flats", self.bestand().flat_text({}, None, []))

    def test_bias_nach_iso_der_naechste_satz(self):
        self.serie("bias", "a", start="2026-01-01 12:00")
        self.serie("bias", "b", start="2026-12-01 12:00")
        self.serie("bias", "c", start="2026-12-26 12:00", iso=400)
        b = self.bestand()
        self.assertEqual(b.bias(self.bedarf())["set"]["session"], "b")
        self.assertEqual(b.bias(self.bedarf(iso=400))["set"]["session"], "c")
        c = b.bias(self.bedarf(iso=100))
        self.assertEqual((c["set"], saetze.public_choice(c, b)["state"]), (None, "info"))        # geht auch ohne

    def test_dark_flats_gehoeren_zu_den_flats(self):
        """ISO und Zeit der Flats zählen, nicht die der Lights – auch hier ohne Rücksicht auf die Sitzung."""
        self.serie("flat", "a", iso=400, exposure=0.02, fnumber=4.0, focal=24.0)
        self.serie("darkflat", "a", iso=800, exposure=0.02)
        self.serie("darkflat", "b", iso=400, exposure=0.05)
        self.serie("darkflat", "c", iso=400, exposure=0.023)                        # Av schwankt: ±25 %
        lights = self.serie("light", "a", 4, fnumber=4.0, focal=24.0)
        c = self.bestand().choose(lights)
        self.assertEqual((c["flat"]["set"]["session"], c["darkflat"]["set"]["session"]), ("a", "c"))
        c = self.bestand().choose(self.serie("light", "d", 4, fnumber=8.0, focal=24.0))
        self.assertEqual((c["flat"]["set"], c["darkflat"]["set"], c["darkflat"]["text"]), (None, None, ""))

    def test_angebote_fuer_den_live_stack(self):
        self.serie("flat", "passt", fnumber=4.0, focal=24.0)
        self.serie("flat", "andere", fnumber=2.8, focal=24.0)
        self.serie("dark", "darks")
        f = saetze.Finder(self.astro, calib.Library(os.path.join(self.astro, "Bibliothek")))
        meta = self.metas[os.path.basename(self.serie("light", "l", 1, fnumber=4.0, focal=24.0)[0])]
        found, text = f.offers(["dark", "flat"], meta, [])
        self.assertEqual([(o["kind"], o["session"], o["fits"]) for o in found],
                         [("dark", "darks", True), ("flat", "passt", True)])
        self.assertEqual((text, "Flats passen: 20 ×" in found[1]["text"]), ("", True))
        found, text = f.offers(["flat"], dict(meta, fnumber=8.0), [])
        self.assertEqual(found, [])
        self.assertIn("(20.12.2026) gehören zu einer anderen Optik", text)


class TestStapelnUndMasters(unittest.TestCase):
    """Mit echten (simulierten) RAW-Dateien: was Siril und WBPP bekommen, und wann ein Master neu entsteht."""

    @classmethod
    def setUpClass(cls):
        cls.sensor = sim.Sensor()

    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="6d-saetze-raw-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.base = os.path.join(self.out, "Astro")
        self.lib = calib.Library(os.path.join(self.base, calib.LIBRARY_FOLDER))

    def frames(self, session, kind, n, temp=20.0, iso=400, exposure=15.0, optics=True, sensor=None, name=None, **light):
        d, out = os.path.join(self.base, session, FOLDER[kind]), []
        os.makedirs(d, exist_ok=True)
        for i in range(n):
            p = os.path.join(d, (name or "%s_%s_%g_%%04d.CR2" % (kind.upper(), session[11:], temp)) % (i + 1))
            m = {"exposure": exposure, "iso": iso, "temp": temp,
                 "time": "%s 23:%02d:00" % (session[:10].replace("-", ":"), i)}
            if optics:
                m.update(fnumber=4.0, focal=24.0, lens="Sim")
            with open(p, "wb") as f:
                f.write(sim.dng_bytes((sensor or self.sensor).frame(min(exposure, 30), iso, temp, **light), m))
            out.append(p)
        return out

    def bestand(self):
        return saetze.Bestand(self.base, self.lib)

    def test_darks_einer_anderen_nacht_fuer_wbpp_und_siril(self):
        self.frames("2026-12-16_M42", "light", 3, 24.0)
        warm = self.frames("2026-12-01_Darks", "dark", 3, 26.0)
        self.frames("2026-12-16_M42", "dark", 3, 10.0)                              # eigene, aber viel zu kalt
        sets = gallery.frame_sets(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual((sets["dark"]["files"], sets["dark"]["from"], sets["dark"]["skipped"]),
                         (warm, "2026-12-01_Darks", 3))
        res = gallery.export_pixinsight(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual(res["counts"], {"light": 3, "dark": 3})
        with open(os.path.join(res["folder"], "LIESMICH.txt"), encoding="utf-8") as f:
            self.assertIn("Darks passen: 3 × ISO 400 · 15 s · 26 °C vom 01.12.2026 (Lights 24 °C)", f.read())
        res = gallery.prepare_siril(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual(len(os.listdir(os.path.join(res["folder"], "darks"))), 3)

    def test_uebersicht_und_toleranz(self):
        self.frames("2026-12-16_M42", "light", 3, 24.0)
        self.frames("2026-12-02_Darks", "dark", 3, 10.0)
        sm = gallery.session_summary(self.out, "2026-12-16_M42", self.lib)
        d = sm["calib"]["dark"]
        self.assertEqual((d["n"], d["state"], d["fits"], sm["need"]["temp"], sm["need"]["needs_darks"]),
                         (0, "warn", False, 24.0, True))
        self.assertEqual((d["nearest"]["session"], sm["calib"]["bias"]["state"]), ("2026-12-02_Darks", "info"))
        o = gallery.calib_overview(self.out, self.lib)
        self.assertEqual(([n["session"] for n in o["needs"]], o["tol"]), (["2026-12-16_M42"], 5.0))
        self.assertEqual([(s["label"], s["used_by"], s["stale"], s["day"]) for s in o["sets"]],
                         [("ISO 400 · 15 s · 10 °C", [], True, "02.12.2026")])
        self.lib.dark_tol = 15                                        # bleibt in der Bibliothek gespeichert
        again = calib.Library(self.lib.root)
        self.assertEqual(again.dark_tol, 15.0)
        o = gallery.calib_overview(self.out, again)
        self.assertEqual((o["needs"][0]["calib"]["dark"]["state"], o["sets"][0]["used_by"]),
                         ("ok", ["2026-12-16_M42"]))

    def test_gleiche_kameranamen_aus_zwei_sitzungen(self):
        """Darks und Dark-Flats teilen sich bei WBPP einen Ordner – IMG_0001 gibt es auf jeder Karte."""
        self.frames("2026-12-16_M42", "light", 3)
        self.frames("2026-12-16_M42", "flat", 3, exposure=0.02, panel=(4000,) * 3)
        a = self.frames("2026-12-01_X", "dark", 3, name="IMG_%04d.CR2")
        b = self.frames("2026-12-02_Y", "darkflat", 3, exposure=0.02, name="IMG_%04d.CR2")
        res = gallery.export_pixinsight(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual((res["counts"]["dark"], res["counts"]["darkflat"]), (3, 3))
        d = os.path.join(res["input"], "Dark")
        self.assertEqual(sorted(os.listdir(d)), ["IMG_%04d%s_DARK.CR2" % (i, x) for i in (1, 2, 3) for x in ("_2", "")])
        for name, src in (("IMG_0001_DARK.CR2", a[0]), ("IMG_0001_2_DARK.CR2", b[0])):
            self.assertTrue(os.path.samefile(os.path.join(d, name), src))
            self.assertEqual(gallery.wbpp_type(os.path.join(d, name)), "DARK")

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_master_gehoert_zum_satz(self):
        self.frames("2026-12-16_M42", "light", 3, 24.0)
        self.frames("2026-12-01_Darks", "dark", 3, 26.0)
        b = self.bestand()
        s = b.sets("dark")[0]
        self.assertTrue(b.stale(s))
        e = b.master(s, log=still)
        b = self.bestand()
        s = b.sets("dark")
        self.assertEqual((len(s), s[0]["master"]["id"], b.stale(s[0]), b.find(e["id"])), (1, e["id"], False, s[0]))
        self.assertTrue(saetze.master_of(dict(e, first=None, source=None), s[0]))   # ältere Masters: Zeit des ersten
        os.rename(os.path.join(self.base, "2026-12-01_Darks"), os.path.join(self.base, "2026-12-01_Anders"))
        b = self.bestand()                                                          # Ordner umbenannt: findet sich
        self.assertEqual((len(b.sets("dark")), b.stale(b.sets("dark")[0])), (1, False))
        more = self.frames("2026-12-01_Anders", "dark", 4, 26.0, name="DARK_Darks_26_%04d.CR2")      # eins mehr
        b = self.bestand()
        self.assertTrue(b.stale(b.sets("dark")[0]))
        logs = []
        e2 = b.master(b.sets("dark")[0], log=lambda *a: logs.append(" ".join(map(str, a))))
        self.assertEqual(([m["id"] for m in self.lib.list()], e2["n"]), ([e2["id"]], 4))      # der alte ist ersetzt
        self.assertTrue(any(x.startswith("Ersetzt: MASTER-DARK") for x in logs), logs)
        for p in more:
            os.remove(p)
        s = self.bestand().sets("dark")                                             # Rohbilder weg: Master bleibt
        self.assertEqual((len(s), s[0]["raw"], s[0]["n"]), (1, 0, 4))
        sets = gallery.frame_sets(self.out, "2026-12-16_M42", self.lib)["dark"]
        self.assertEqual((sets["files"], sets["master"]["id"]), ([], e2["id"]))

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_flats_warten_auf_ihre_dark_flats(self):
        """Der Master-Flat zieht Dark-Flats ab, sonst Bias, sonst den Schwarzwert. Kommen bessere, ist er überholt."""
        self.frames("2026-12-01_A", "flat", 3, exposure=0.02, panel=(4000, 5000, 3000))
        b = self.bestand()
        flat = b.master(b.sets("flat")[0], log=still)
        self.assertTrue(flat["flatcal"].startswith("Schwarzwert"))
        self.frames("2026-12-02_B", "bias", 3, exposure=1 / 4000)
        b = self.bestand()
        self.assertTrue(b.stale(b.sets("flat")[0]))
        flat = b.master(b.sets("flat")[0], log=still)                               # baut den Bias gleich mit
        self.assertTrue(flat["flatcal"].startswith("MASTER-BIAS_"))
        self.frames("2026-12-03_C", "darkflat", 3, exposure=0.02)
        b = self.bestand()
        self.assertTrue(b.stale(b.sets("flat")[0]))
        flat = b.master(b.sets("flat")[0], log=still)
        self.assertTrue(flat["flatcal"].startswith("MASTER-DARKFLAT_"))
        b = self.bestand()
        self.assertEqual([b.stale(s) for k in saetze.KINDS for s in b.sets(k)], [False] * 3)
        self.assertEqual(sorted(e["kind"] for e in self.lib.list()), ["bias", "darkflat", "flat"])

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_bias_anderer_bildgroesse(self):
        """Bias in mRAW passen nicht zu Flats in RAW: Der Master-Flat entsteht ohne sie und gilt trotzdem als fertig."""
        self.frames("2026-12-01_A", "flat", 3, exposure=0.02, panel=(4000, 5000, 3000))
        with mock.patch.multiple(sim, RAW_W=1024, RAW_H=684):
            self.frames("2026-12-02_B", "bias", 3, exposure=1 / 4000, sensor=sim.Sensor())
        b = self.bestand()
        flat = b.master(b.sets("flat")[0], log=still)
        self.assertTrue(flat["flatcal"].startswith("Schwarzwert"))
        b = self.bestand()
        self.assertFalse(b.stale(b.sets("flat")[0]))
        self.frames("2026-12-03_C", "bias", 3, exposure=1 / 4000)                    # jetzt auch in RAW
        b = self.bestand()
        self.assertTrue(b.stale(b.sets("flat")[0]))
        self.assertTrue(b.master(b.sets("flat")[0], log=still)["flatcal"].startswith("MASTER-BIAS_"))

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_finder_baut_fehlende_masters(self):
        self.frames("2026-12-01_Darks", "dark", 3, 10.0)
        meta = {"iso": 400, "exposure": 15.0, "temp": 24.0, "model": None}
        f = saetze.Finder(self.base, self.lib, log=still)
        e, text = f.pick("dark", meta, [])                                          # 14 °C zu kalt: kein Dark
        self.assertEqual((e, "Keine passenden Darks" in text), (None, True))
        self.assertEqual(self.lib.list(), [])
        e, _ = f.pick("dark", meta, [], optimize=True)                              # k gleicht es aus: bauen
        self.assertEqual((e["kind"], e["n"]), ("dark", 3))
        sid = f.bestand().sets("dark")[0]["id"]
        self.assertEqual(f.get(sid), f.get(e["id"]))                                # Satz oder Master: dasselbe
        self.assertEqual(f.get(sid)[0]["id"], e["id"])
        self.assertIn("Darks gewählt: 3 × ISO 400", f.get(sid)[1])
        self.assertEqual(f.get("gibt/es/nicht"), (None, ""))
        self.assertIsNone(f.pick("dark", meta, [], shape=(8, 12), optimize=True)[0])     # andere Bildgröße

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_lichtabfall_an_echten_rohbildern(self):
        """Gleiche Vignettierung in Light und Flat hebt sich auf, eine fremde bleibt übrig – trotz Stadtlicht."""
        andere = sim.Sensor()
        andere.vig = [[max(0.05, 1 - 2.2 * (1 - v)) for v in row] for row in andere.vig]
        stars = sim.sky_stars(sim.make_stars(), 0)
        lights = self.frames("2026-12-26_M42", "light", 2, iso=1600, exposure=30.0, optics=False, sky=(4, 9, 6.3),
                             stars=stars)
        self.frames("2026-12-01_Richtig", "flat", 3, exposure=0.02, optics=False, panel=(4000, 6000, 3000))
        self.frames("2026-12-25_Falsch", "flat", 3, exposure=0.02, optics=False, sensor=andere,
                    panel=(4000, 6000, 3000))
        cache = os.path.join(self.out, "messwerte")
        b = saetze.Bestand(self.base, self.lib, cache)
        c = b.flat(saetze.need_of(lights), lights)
        self.assertEqual((c["set"]["session"], c["fits"]), ("2026-12-01_Richtig", True), c["text"])
        self.assertLess(abs(c["rest"]), 0.06)
        falsch = b.flats(saetze.need_of(lights), lights)[-1]
        self.assertEqual((falsch["set"]["session"], falsch["fits"]), ("2026-12-25_Falsch", False))
        self.assertGreater(abs(falsch["rest"]), 0.2)
        look = b.look(c["set"])
        self.assertAlmostEqual(look["vignette"], sim.VIGNETTE, delta=0.06)
        self.assertAlmostEqual(look["level"], 6000 / (sim.RAW_WHITE - sim.RAW_BLACK), delta=0.03)
        self.assertEqual(len(os.listdir(cache)), 8)                                 # 2 Lights, 2 × 3 Flats gemerkt
        e = b.master(c["set"], log=still)                                           # auch am Master messbar
        self.assertAlmostEqual(lichtabfall.master(self.lib.path(e["id"]))["vignette"], look["vignette"], delta=0.02)
        self.assertEqual(lichtabfall.lights([os.path.join(self.out, "fehlt.CR2")]), [])


if __name__ == "__main__":
    unittest.main()
