"""Unbrauchbare Lights erkennen (studio/auslese.py) – an nachgemachten Messwerten, ohne Bilder zu rechnen, dazu das
Übernehmen der Auslese in der Bildverwaltung."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "studio")]

import gallery  # noqa: E402
import imaging  # noqa: E402

np = imaging.np
if np is not None:
    import auslese

SHAPE = (1800, 2700)
SESSION = "2026-12-21_Orion"


def frames(n=20, seed=1, sky=1000.0, drift=0.0, exposure=30.0, noise=0.002):
    """n Messwerte wie von auslese.measure: Vignette, Stadtlicht unten, langsame Drift, 500 Sterne."""
    rng = np.random.default_rng(seed)
    rows, cols = auslese.GRID
    y, x = np.mgrid[0:rows, 0:cols] / np.array([rows, cols], float)[:, None, None]
    shape = (1 - 0.6 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)) * (1 + 0.3 * y)
    pts = np.stack([rng.uniform(20, SHAPE[1] - 20, 500), rng.uniform(20, SHAPE[0] - 20, 500)], 1)
    flux = np.sort(rng.pareto(1.5, 500) * 500 + 300)[::-1]
    out = []
    for i in range(n):
        level = sky * (1 + drift * i / max(n - 1, 1) * (1 + 0.3 * x))
        out.append({"pts": pts + rng.normal(0, 0.1, pts.shape), "flux": flux * rng.normal(1, 0.02, 500),
                    "peak": np.full(500, 2000.0), "sky": level * shape * rng.normal(1, noise, (rows, cols)),
                    "shape": SHAPE, "white": 13000.0, "stars": 500, "fwhm": 1.95 + rng.normal(0, 0.02), "elong": 1.13,
                    "iso": 800, "exposure": exposure, "time": "2026-12-22 00:%02d:%02d" % (i // 2, i % 2 * 30)})
    return out


def cloud(m, x0, x1, y0=0.0, y1=1.0, bright=0.5, dim=0.8):
    """Wolke im Ausschnitt (Anteile): Himmel heller, Sterne schwächer."""
    rows, cols = m["sky"].shape
    box = np.s_[int(y0 * rows):int(y1 * rows), int(x0 * cols):int(x1 * cols)]
    m["sky"][box] *= 1 + bright
    x, y = m["pts"][:, 0] / SHAPE[1], m["pts"][:, 1] / SHAPE[0]
    m["flux"] = np.where((x >= x0) & (x < x1) & (y >= y0) & (y < y1), m["flux"] * dim, m["flux"])


@unittest.skipUnless(np is not None, "braucht numpy (venv)")
class TestBewertung(unittest.TestCase):
    def bewerte(self, ms, level="mittel", fields=None):
        fields = fields or [0] * len(ms)
        self.ev = auslese.evaluate(ms, fields, 0)
        return [auslese.judge(m, f, 0, e, level) for m, f, e in zip(ms, fields, self.ev)]

    def test_klare_nacht(self):
        for level in auslese.LEVELS:
            self.assertEqual(self.bewerte(frames(), level), [[]] * 20, level)
        self.assertLess(max(e["clouds"] for e in self.ev), 0.01)

    def test_mond_geht_auf(self):
        """Der Himmel wird über die Serie um 35 % heller, rechts mehr als links – das sind keine Wolken."""
        self.assertEqual(self.bewerte(frames(30, drift=0.35)), [[]] * 30)

    def test_wolkenband_zieht_durch(self):
        ms = frames(30)
        for i, x in zip(range(10, 20), np.linspace(-0.3, 0.9, 10)):
            cloud(ms[i], max(0, x), min(1, x + 0.4))
        why = self.bewerte(ms)
        self.assertEqual([i for i, w in enumerate(why) if w and i != 10], list(range(11, 20)))    # 10: erst am Rand
        self.assertTrue(why[15][0].startswith("Wolken auf"), why[15])
        self.assertAlmostEqual(self.ev[15]["clouds"], 0.4, delta=0.06)
        cells = np.array(list(self.ev[15]["map"])).reshape(auslese.GRID)
        self.assertTrue((cells[:, 0] == "0").all())
        self.assertIn(cells[12, int(0.55 * auslese.GRID[1])], "3456")        # 50 % heller → etwa 4 von 9

    def test_meist_bewoelkt(self):
        """Nur ein Drittel klar: Der Vergleich findet den klaren Himmel trotzdem."""
        ms = frames(30)
        rng = np.random.default_rng(3)
        for i in range(5, 25):
            x = rng.uniform(0, 0.4)
            cloud(ms[i], x, x + 0.6, bright=rng.uniform(0.3, 1.5), dim=0.7)
        why = self.bewerte(ms)
        self.assertEqual([i for i, w in enumerate(why) if not w], list(range(5)) + list(range(25, 30)))

    def test_dunkle_wolken_und_tau(self):
        """Ohne Stadtlicht verraten sich Wolken nur dadurch, dass die Sterne schwächer werden."""
        ms = frames()
        cloud(ms[7], 0, 1, bright=0.0, dim=0.5)
        why = self.bewerte(ms)
        self.assertRegex(why[7][0], "^Sterne (49|50|51) % schwächer")
        self.assertEqual(sum(map(bool, why)), 1)

    def test_dach_im_bild(self):
        ms = frames()
        ms[19]["sky"][-4:, -12:] *= 0.2
        self.assertIn("verdeckt", self.bewerte(ms)[19][0])

    def test_wind_und_nachfuehrung(self):
        ms = frames()
        ms[3]["fwhm"], ms[4]["elong"] = 3.1, 1.7
        ms[5]["fwhm"] = 2.4                                         # 1,23-fach: nur bei „streng“
        why = self.bewerte(ms)
        self.assertTrue(why[3][0].startswith("Sterne unscharf (FWHM 3.1 statt ~1.9") or "2.0" in why[3][0], why[3])
        self.assertTrue(why[4][0].startswith("Sterne länglich"), why[4])
        self.assertEqual(sum(map(bool, why)), 2)
        self.assertTrue(self.bewerte(ms, "streng")[5])

    def test_ohne_nachfuehrung_sind_alle_unbrauchbar(self):
        """26.12.2026: 50 Lights mit Strichen. Untereinander gleich, fiel keines auf – und WBPP scheiterte daran."""
        ms = frames()
        for m in ms:
            m.update(elong=3.8, fwhm=4.26)
        for level in auslese.LEVELS:
            self.assertEqual(self.bewerte(ms, level), [["Strichspuren (3.8 : 1) – Nachführung aus?"]] * 20)
        self.assertTrue(auslese.hopeless(ms).startswith("In allen 20 Lights sind die Sterne Striche – die Nachführung"))
        self.assertIn("allen 20 Lights der Stichprobe (von 90)", auslese.hopeless(ms, 90))
        ms[7].update(elong=1.13, fwhm=1.95)                         # eines ist gut: Es lässt sich etwas auslesen …
        self.assertEqual([i for i, w in enumerate(self.bewerte(ms)) if not w], [7])
        self.assertEqual((auslese.hopeless(ms), auslese.hopeless([])), ("", ""))
        self.assertAlmostEqual(self.ev[0]["usual"]["elong"], 1.13)  # … und nur brauchbare Bilder sind „üblich“

    def test_scheiben_statt_sterne(self):
        ms = frames(4)
        for m in ms:
            m["fwhm"] = 4.43
        self.assertEqual(self.bewerte(ms), [["Sterne stark unscharf (FWHM 4.4 px) – Fokus?"]] * 4)
        self.assertIn("der Fokus stimmte nicht", auslese.hopeless(ms))
        self.assertTrue(auslese.hopeless(ms[:1]).startswith("In diesem Light sind"))
        ms = frames(4)
        for m in ms:
            m["elong"] = 1.76                                       # Stativ, 24 mm, 30 s: länglich, aber zu stapeln
        self.assertEqual(self.bewerte(ms), [[]] * 4)

    def test_stufen_sind_geordnet(self):
        ms = frames(30)
        for i in range(8, 24):
            cloud(ms[i], 0, (i - 7) / 20)
        bad = {level: {i for i, w in enumerate(self.bewerte(ms, level)) if w} for level in auslese.LEVELS}
        self.assertTrue(bad["locker"] < bad["mittel"] < bad["streng"], bad)

    def test_belichtungen_getrennt(self):
        """60 s neben 30 s: doppelt so heller Himmel, aber keine Wolken."""
        ms = frames(10) + frames(10, sky=2000.0, exposure=60.0)
        self.assertEqual(self.bewerte(ms), [[]] * 20)
        self.assertEqual([len(g) for g in auslese.groups(ms, range(20))], [10, 10])

    def test_wenige_oder_andere_bilder(self):
        self.assertEqual(self.bewerte(frames(2)), [[], []])                 # kein Vergleich möglich
        ms = frames(6)
        ms[2] = {"pts": np.zeros((0, 2)), "stars": 0, "fwhm": None, "elong": None, "error": "abgeschnitten",
                 "iso": None, "exposure": None, "time": None}
        ms[3]["stars"] = 4
        why = self.bewerte(ms, fields=[0, 0, None, None, 1, 0])
        self.assertEqual(why, [[], [], ["nicht lesbar"], ["kaum Sterne (4)"], ["anderer Bildausschnitt"], []])

    def test_bildfelder(self):
        ms = frames(3) + frames(2, seed=9)
        self.assertEqual(auslese.assign_fields(ms), [0, 0, 0, 1, 1])

    def test_kaputte_datei_haelt_die_pruefung_nicht_auf(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "LIGHT_x_0001.CR2")
            with open(p, "wb") as f:
                f.write(b"II*\0" + b"\0" * 100)
            seen = []
            m = auslese.measure_all([p], lambda *a: seen.append(a))[0]
        self.assertTrue(m["error"])
        self.assertEqual(seen, [(1, 1, "LIGHT_x_0001.CR2")])


@unittest.skipUnless(np is not None, "braucht numpy (venv)")
class TestUebernehmen(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="6d-auslese-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.base = os.path.join(self.out, "Astro", SESSION)
        self.names = ["LIGHT_Orion_20261222-0004%02d_ISO800_30s_f4_%04d.CR2" % (i, i) for i in range(1, 7)]
        for n in self.names:
            for ext in ("", ".JPG"):
                self.write("lights", os.path.splitext(n)[0] + (ext or ".CR2"))
        level = {"locker": [], "mittel": [], "streng": []}
        rows = [{"name": n, "time": "2026-12-21 23:04:00", "exposure": 30.0, "stars": 500, "field": 0, "fwhm": 1.9,
                 "elong": 1.1, "clouds": 0.0, "dark": 0.0, "light": 1.0, "sky": 1000.0, "map": "0" * 864,
                 "why": dict(level, mittel=["Wolken auf 40 % des Bilds"] if i in (1, 2) else [])}
                for i, n in enumerate(self.names)]
        gallery._write_check(self.base, {"v": gallery.CHECK_VERSION, "time": "2026-12-22 12:00", "n": 6, "main": 6,
                                         "fields": 1, "frames": rows, "other_field": 0, "first_other": None,
                                         "decided": None})

    def write(self, folder, name):
        os.makedirs(os.path.join(self.base, folder), exist_ok=True)
        open(os.path.join(self.base, folder, name), "wb").close()

    def lights(self, folder="lights"):
        d = os.path.join(self.base, folder)
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def test_hin_und_zurueck(self):
        st = gallery.check_status(self.out, SESSION)
        self.assertEqual((st["kept"], st["out"], st["clouds"], len(st["suggest"]), st["decided"], st["stale"]),
                         (6, 0, 2, 2, None, False))
        res = gallery.apply_selection(self.out, SESSION, self.names[1:3])
        self.assertEqual(res, {"out": 2, "back": 0, "kept": 4})
        self.assertEqual(len(self.lights("verworfen/lights")), 4)            # RAW und JPEG zusammen
        st = gallery.check_status(self.out, SESSION)
        self.assertEqual((st["kept"], st["out"], st["suggest"], st["stale"]), (4, 2, [], False))
        self.assertTrue(st["decided"])
        view = gallery.selection(self.out, SESSION)
        self.assertEqual([f["here"] for f in view["frames"]], [True, False, False, True, True, True])
        self.assertEqual(view["frames"][0]["clock"], "00:04:01")             # Uhr des Macs aus dem Namen, nicht EXIF
        self.assertTrue(view["frames"][1]["preview"].endswith("verworfen/lights/" + self.names[1][:-4] + ".JPG"))
        res = gallery.apply_selection(self.out, SESSION, [self.names[2], self.names[5]])
        self.assertEqual(res, {"out": 1, "back": 1, "kept": 4})
        self.assertIn(self.names[1], self.lights())

    def test_gespeicherte_pruefung_bekommt_die_festen_grenzen(self):
        """Prüfungen bis zum 26.12.2026 kennen keine Striche, die Messwerte stehen aber drin."""
        with open(os.path.join(self.base, gallery.CHECK_FILE), encoding="utf-8") as f:
            check = json.load(f)
        for i, f in enumerate(check["frames"]):
            f.update(elong=3.8 if i < 4 else 1.1, fwhm=4.3 if i < 5 else 1.9)
        gallery._write_check(self.base, check)
        st = gallery.check_status(self.out, SESSION)
        self.assertEqual({k: st[k] for k in ("kept", "good", "trails", "blurred", "clouds", "other_field", "hopeless")},
                         {"kept": 6, "good": 1, "trails": 4, "blurred": 1, "clouds": 0, "other_field": 0,
                          "hopeless": ""})
        self.assertTrue(gallery.selection(self.out, SESSION)["frames"][0]["why"]["locker"][0].startswith("Strich"))
        gallery.cull(self.out, ["Astro/%s/lights/%s" % (SESSION, self.names[5])])          # das gute ist weg
        st = gallery.check_status(self.out, SESSION)
        self.assertEqual((st["kept"], st["good"], len(st["suggest"])), (5, 0, 5))
        self.assertTrue(st["hopeless"].startswith("In allen 5 Lights sind die Sterne Striche"))

    def test_hauptfeld_bestimmen_die_brauchbaren(self):
        """Erst vier Lights mit Strichen, dann zwei gute nach neuem Ausrichten: Die guten sind das Hauptfeld."""
        ms = frames(4) + frames(2, seed=9)
        for m in ms[:4]:
            m.update(elong=3.8, fwhm=4.26)
        with mock.patch.object(auslese, "measure_all", return_value=ms):
            res = gallery.check_lights(self.out, SESSION)
        why = [f["why"]["mittel"] for f in res["frames"]]
        self.assertEqual((why[4:], res["good"], res["main"], res["hopeless"]), ([[], []], 2, 2, ""))
        self.assertTrue(all(w[0].startswith("Strichspuren") for w in why[:4]), why)

    def test_stichprobe_vor_dem_stapeln(self):
        """Ungeprüfte Lights sieht sich das Studio vor dem Stapeln an; geprüfte hat die Oberfläche schon gemeldet."""
        for i in range(7, 25):
            self.write("lights", "LIGHT_Orion_20261222-0005%02d_ISO800_30s_f4_%04d.CR2" % (i, i))
        seen = []

        def measured(paths):
            seen.append([int(p[-8:-4]) for p in paths])
            return [dict(m, elong=3.8, fwhm=4.26) for m in frames(len(paths))]
        with mock.patch.object(auslese, "measure_all", measured), mock.patch.object(imaging, "missing", lambda: None):
            self.assertEqual((gallery.stack_problem(self.out, SESSION), seen), ("", []))
            os.remove(os.path.join(self.base, gallery.CHECK_FILE))
            text = gallery.stack_problem(self.out, SESSION)
        self.assertEqual(seen, [[1, 4, 7, 10, 13, 16, 19, 22]])
        self.assertIn("allen 8 Lights der Stichprobe (von 24) sind die Sterne Striche", text)
        with mock.patch.object(auslese, "measure_all", lambda paths: frames(len(paths))):
            self.assertEqual(gallery.stack_problem(self.out, SESSION), "")

    def test_neue_lights_und_geloeschte(self):
        self.write("lights", "LIGHT_Orion_20261222-000500_ISO800_30s_f4_0007.CR2")
        self.assertTrue(gallery.check_status(self.out, SESSION)["stale"])
        os.remove(os.path.join(self.base, "lights", self.names[0]))
        self.assertEqual(len(gallery.selection(self.out, SESSION)["frames"]), 5)

    def test_grenzen(self):
        for bad, text in ((self.names, "kein Light"), (["../x.CR2"], "Unbekanntes Light")):
            with self.assertRaisesRegex(ValueError, text):
                gallery.apply_selection(self.out, SESSION, bad)
        self.assertEqual(len(self.lights()), 12)

    def test_alte_pruefung_gilt_nicht(self):
        with open(os.path.join(self.base, gallery.CHECK_FILE), "w") as f:
            json.dump({"time": "2026-12-17 17:00", "n": 1, "main": 1, "frames": [{"name": "x", "why": None}]}, f)
        self.assertIsNone(gallery.check_status(self.out, SESSION))
        with self.assertRaisesRegex(ValueError, "Noch nicht geprüft"):
            gallery.selection(self.out, SESSION)


if __name__ == "__main__":
    unittest.main()
