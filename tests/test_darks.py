"""Darkverwaltung (studio/darks.py): Sätze bilden, nach ISO, Zeit und Temperatur wählen, beim Stapeln verwenden."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "studio"), os.path.join(ROOT, "sim")]

import calib  # noqa: E402
import darks  # noqa: E402
import gallery  # noqa: E402
import imaging  # noqa: E402
import sim6d as sim  # noqa: E402

LIGHTS = {"iso": 800, "exposure": 30.0, "temp": 20.0, "model": "Canon EOS 6D"}


def meta(i=0, iso=800, exposure=30.0, temp=20.0, model="Canon EOS 6D"):
    return {"iso": iso, "exposure": exposure, "temp": temp, "model": model, "fnumber": None, "focal": None,
            "lens": None, "time": "2026-12-%02d 22:%02d:%02d" % (1 + i // 3600, i // 60 % 60, i % 60)}


class Fall(unittest.TestCase):
    """Dateien nur auf dem Papier: die Metadaten kommen aus self.metas."""
    def setUp(self):
        self.metas, real = {}, imaging.meta_cached
        imaging.meta_cached = lambda p: self.metas[os.path.basename(p)]
        self.addCleanup(setattr, imaging, "meta_cached", real)

    def serie(self, session, n, start=0, temps=None, **kw):
        names = []
        for i in range(n):
            name = "%s_%04d.CR2" % (session, start + i)
            self.metas[name] = meta(start + i, **dict(kw, **({"temp": temps[i]} if temps else {})))
            names.append("/x/%s/darks/%s" % (session, name))
        return names

    def satz(self, session, n=20, **kw):
        sets = darks.group(self.serie(session, n, **kw), session)
        self.assertEqual(len(sets), 1)
        return sets[0]


class TestSaetze(Fall):
    def test_nach_iso_und_zeit(self):
        files = self.serie("a", 5) + self.serie("a", 4, 100, iso=1600) + self.serie("a", 3, 200, exposure=3.2)
        files += self.serie("a", 6, 300, exposure=1 / 4000)                       # nur Bias, kein Dark
        sets = darks.group(files + ["/x/a/darks/a_0000.JPG"], "a")
        self.assertEqual(sorted((s["iso"], s["exposure"], s["n"]) for s in sets),
                         [(800, 3.2, 3), (800, 30.0, 5), (1600, 30.0, 4)])

    def test_bulb_zeiten_schwanken(self):
        files = [f for i, e in enumerate((15.03, 14.98, 15.1)) for f in self.serie("a", 1, i, exposure=e)]
        sets = darks.group(files, "a")
        self.assertEqual([(s["exposure"], s["n"]) for s in sets], [(15.0, 3)])

    def test_kalt_begonnen_und_warm_wiederholt(self):
        """Zwei Anläufe in einer Nacht dürfen sich nicht zu einer falschen Mitteltemperatur vermischen."""
        sets = darks.group(self.serie("a", 8, temps=[12, 12, 13, 13, 25, 26, 26, 27]), "a")
        self.assertEqual([(s["tmin"], s["tmax"], s["n"]) for s in sets], [(12, 13, 4), (25, 27, 4)])

    def test_spanne_hoechstens_zehn_grad(self):
        one = darks.group(self.serie("a", 10, temps=list(range(21, 31))), "a")       # wie M42: 21–30 °C
        self.assertEqual([s["n"] for s in one], [10])
        two = darks.group(self.serie("b", 21, temps=list(range(10, 31))), "b")
        self.assertTrue(len(two) >= 2 and all(s["tmax"] - s["tmin"] <= darks.SPAN for s in two))
        self.assertEqual(sum(s["n"] for s in two), 21)

    def test_ohne_temperatur(self):
        self.assertIsNone(self.satz("a", temp=None)["temp"])


class TestAuswahl(Fall):
    def wahl(self, sets, session="heute", tol=5.0, **want):
        return darks.select(sets, dict(LIGHTS, **want), tol, session)

    def test_iso_zeit_und_kamera_muessen_stimmen(self):
        for kw in ({"iso": 1600}, {"exposure": 60.0}, {"exposure": 27.0}, {"model": "Canon EOS 5D"}):
            c = self.wahl([self.satz("alt", **kw)])
            self.assertEqual((c["set"], c["nearest"]), (None, None), kw)

    def test_temperatur_innerhalb_der_toleranz(self):
        s = self.satz("alt", temp=25.0)
        self.assertIs(self.wahl([s])["set"], s)
        c = self.wahl([s], temp=19.0)                                     # 6 °C daneben, fremde Sitzung: nie
        self.assertEqual((c["set"], c["fits"]), (None, False))
        self.assertIs(c["nearest"], s)
        self.assertIs(self.wahl([s], temp=19.0, tol=8.0)["set"], s)

    def test_naehere_temperatur_dann_eigene_sitzung_dann_neuere(self):
        eigen, nah = self.satz("heute", temp=24.0), self.satz("alt", temp=20.0)
        self.assertIs(self.wahl([eigen, nah])["set"], nah)
        fast = self.satz("alt2", temp=24.5)
        self.assertIs(self.wahl([fast, eigen])["set"], eigen)             # fast gleich warm: die eigene Sitzung
        neu = self.satz("neu", temp=20.0, start=7200)
        self.assertIs(self.wahl([nah, neu])["set"], neu)

    def test_wenige_bilder_nur_wenn_nichts_besseres_passt(self):
        wenig, viel = self.satz("heute", n=4, temp=20.0), self.satz("alt", temp=23.0)
        self.assertIs(self.wahl([wenig, viel])["set"], viel)
        self.assertIs(self.wahl([wenig])["set"], wenig)
        self.assertIsNone(self.wahl([self.satz("fremd", n=2)])["set"])    # unter 3 gibt es keinen Master

    def test_notloesung_nur_aus_der_eigenen_sitzung(self):
        """Wie TenneMilkyway: Darks der Sitzung 10 °C kälter – besser als nichts, aber mit Meldung."""
        c = self.wahl([self.satz("heute", temp=27.0)], temp=37.0)
        self.assertEqual((c["fits"], c["own"], c["delta"]), (False, True, -10.0))
        text = darks.describe(dict(LIGHTS, temp=37.0), c, 5.0)
        self.assertIn("10 °C kälter als die Lights (27 statt 37 °C", text)

    def test_rohbilder_vor_reinem_master(self):
        roh = self.satz("alt", temp=24.0)
        nur = dict(self.satz("weg", temp=20.0), raw=0, frames=[])
        self.assertIs(self.wahl([nur, roh])["set"], roh)                  # WBPP braucht Rohbilder
        self.assertIs(self.wahl([nur])["set"], nur)

    def test_unbekannte_temperatur_passt_aber_zuletzt(self):
        ohne, mit = self.satz("a", temp=None), self.satz("b", temp=22.0)
        self.assertIs(self.wahl([ohne, mit])["set"], mit)
        self.assertTrue(self.wahl([ohne])["fits"])

    def test_bedarf_ist_die_mittlere_temperatur_der_lights(self):
        want = darks.need([meta(i, temp=t) for i, t in enumerate((22, 24, 27, 29, 30))] + [meta(9, iso=100, temp=5)])
        self.assertEqual((want["iso"], want["exposure"], want["temp"], want["tmin"]), (800, 30.0, 27, 22))
        self.assertTrue(darks.needed(want))
        self.assertFalse(darks.needed(dict(want, exposure=1 / 60)))
        self.assertIsNone(darks.need([]))

    def test_texte(self):
        want = dict(LIGHTS, exposure=3.2)
        self.assertEqual(darks.label(want), "ISO 800 · 3,2 s · 20 °C")
        c = darks.select([self.satz("alt", exposure=3.2, temp=10.0)], want, 5.0, "heute")
        self.assertIn("Am nächsten: 10 °C aus alt, 10 °C kälter", darks.describe(want, c, 5.0))


class TestStapelnMitVerwaltung(unittest.TestCase):
    """Mit echten (simulierten) RAW-Dateien: was Siril und WBPP bekommen."""
    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="6d-darks-test-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.sensor = sim.Sensor()
        self.lib = calib.Library(os.path.join(self.out, "Astro", calib.LIBRARY_FOLDER))
        self.lights = self.frames("2026-12-16_M42", "lights", 3, 24.0)

    def frames(self, session, folder, n, temp, iso=400, exposure=15.0):
        d, out = os.path.join(self.out, "Astro", session, folder), []
        os.makedirs(d, exist_ok=True)
        for i in range(n):
            p = os.path.join(d, "%s_%s_%g_%04d.CR2" % (folder.upper()[:-1], session[11:], temp, i + 1))
            with open(p, "wb") as f:
                f.write(sim.dng_bytes(self.sensor.frame(0.1, iso, temp), {
                    "exposure": exposure, "iso": iso, "temp": temp, "time": "%s 23:%02d:00".replace("-", ":") % (
                        session[:10].replace("-", ":"), i), "fnumber": 4.0, "focal": 24.0, "lens": "Sim"}))
            out.append(p)
        return out

    def test_darks_einer_anderen_nacht_ohne_master(self):
        """Früher fand das Studio fremde Darks nur über einen Master der Bibliothek."""
        warm = self.frames("2026-12-01_Darks", "darks", 3, 26.0)
        self.frames("2026-12-02_Darks", "darks", 3, 10.0)
        sets = gallery.frame_sets(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual((sets["dark"]["files"], sets["dark"]["from"]), (warm, "2026-12-01_Darks"))
        res = gallery.export_pixinsight(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual(res["counts"], {"light": 3, "dark": 3})
        with open(os.path.join(res["folder"], "LIESMICH.txt"), encoding="utf-8") as f:
            self.assertIn("aus 2026-12-01_Darks (Lights 24 °C)", f.read())
        res = gallery.prepare_siril(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual(len(os.listdir(os.path.join(res["folder"], "darks"))), 3)

    def test_uebersicht_und_toleranz(self):
        self.frames("2026-12-02_Darks", "darks", 3, 10.0)
        sm = gallery.session_summary(self.out, "2026-12-16_M42", self.lib)
        self.assertEqual((sm["calib"]["dark"]["n"], sm["dark"]["fits"], sm["dark"]["need"]["temp"]), (0, False, 24.0))
        self.assertEqual(sm["dark"]["nearest"]["session"], "2026-12-02_Darks")
        o = gallery.darks_overview(self.out, self.lib)
        self.assertEqual(([n["session"] for n in o["needs"]], o["tol"]), (["2026-12-16_M42"], 5.0))
        self.assertEqual([(s["label"], s["used_by"], s["master_missing"]) for s in o["sets"]],
                         [("ISO 400 · 15 s · 10 °C", [], True)])
        self.lib.dark_tol = 15                                        # bleibt in der Bibliothek gespeichert
        again = calib.Library(self.lib.root)
        self.assertEqual(again.dark_tol, 15.0)
        o = gallery.darks_overview(self.out, again)
        self.assertEqual((o["needs"][0]["fits"], o["sets"][0]["used_by"]), (True, ["2026-12-16_M42"]))

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_master_gehoert_zum_satz(self):
        files = self.frames("2026-12-01_Darks", "darks", 3, 26.0)
        base = os.path.join(self.out, "Astro")
        s = darks.collection(base, self.lib)[0]
        self.assertTrue(darks.master_missing(s))
        e = calib.build_master(self.lib, "dark", s["frames"], log=lambda *a: None, exposure=s["exposure"],
                               source=s["session"])
        s = darks.collection(base, self.lib)
        self.assertEqual((len(s), s[0]["master"]["id"], darks.master_missing(s[0])), (1, e["id"], False))
        self.assertTrue(darks.master_of(dict(e, first=None, source=None), s[0]))     # ältere Masters: Zeit des ersten
        more = self.frames("2026-12-01_Darks", "darks", 4, 26.0)                    # ein Dark kam dazu
        self.assertTrue(darks.master_missing(darks.collection(base, self.lib)[0]))
        for p in more:
            os.remove(p)
        s = darks.collection(base, self.lib)                                        # Rohbilder weg: Master bleibt
        self.assertEqual((len(s), s[0]["raw"], s[0]["n"]), (1, 0, 3))
        sets = gallery.frame_sets(self.out, "2026-12-16_M42", self.lib)["dark"]
        self.assertEqual((sets["files"], sets["master"]["id"]), ([], e["id"]))
        self.assertEqual(len(files), 3)

    @unittest.skipUnless(imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_live_stack_nimmt_keinen_zu_kalten_master(self):
        frames = [(p, imaging.read_meta(p)) for p in self.frames("2026-12-01_Darks", "darks", 3, 10.0)]
        e = calib.build_master(self.lib, "dark", frames, log=lambda *a: None)
        self.assertIsNone(self.lib.best("dark", 400, 15.0, 24.0))
        self.assertEqual(self.lib.best("dark", 400, 15.0, 14.0)["id"], e["id"])
        self.assertEqual(self.lib.best("dark", 400, 15.0, 24.0, optimize=True)["id"], e["id"])   # k gleicht aus


if __name__ == "__main__":
    unittest.main()
