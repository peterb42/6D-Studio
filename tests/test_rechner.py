"""Tests für 6D Rechner (rechner/6d-rechner.py) und seine Anbindung im Studio (studio/rechner.py).

Der Dienst läuft im selben Prozess auf einem freien Port, PixInsight ist ein Ersatz (tests/fake_pixinsight.py).
Ausführen:  .venv/bin/python -m unittest tests.test_rechner -v
"""
import importlib.util
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "studio"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import fake_pixinsight  # noqa: E402
import calib  # noqa: E402
import gallery  # noqa: E402
import imaging  # noqa: E402
import rechner  # noqa: E402

_spec = importlib.util.spec_from_file_location("rechner_dienst", os.path.join(ROOT, "rechner", "6d-rechner.py"))
dienst = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dienst)
HAS_NUMPY = imaging.np is not None
dienst.log = lambda text: None                                     # Meldungen des Dienstes nicht in die Testausgabe


def write(path, size, age=0.0):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(os.urandom(size))
    if age:
        t = time.time() - age
        os.utime(path, (t, t))
    return path


def master(path, w=6, h=4, **cards):
    """Kleines FITS wie ein Master – ohne numpy, denn auf dem Rechner fehlt es vielleicht."""
    head = {"SIMPLE": True, "BITPIX": -32, "NAXIS": 2, "NAXIS1": w, "NAXIS2": h, "ISOSPEED": 800, "EXPTIME": 30.0,
            "CCD-TEMP": 20.0, "NCOMBINE": 30, "INSTRUME": "Canon EOS 6D", "DATE-OBS": "2026-12-26T21:00:00",
            "FIRSTIMG": "D1.CR2", "SOURCE": "2026-12-26_M31", "DATE": "2026-12-26T23:00:00"}
    head.update(cards)
    text = "".join(imaging._card(k, v) for k, v in head.items()) + "END".ljust(80)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write((text + " " * (-len(text) % 2880)).encode("ascii") + os.urandom(4 * w * h))
    return path


class TestRechner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="6d-rechner-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.exe = fake_pixinsight.make(os.path.join(self.tmp, "app"))
        self.worker = dienst.Worker(os.path.join(self.tmp, "daten"), self.exe, name="test-pc", prefix=[])
        self.httpd = dienst.serve(self.worker, "geheim", "127.0.0.1", 0)
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        self.client = rechner.Client(self.url, "geheim")

    def lights(self, n, size=1500):
        src = os.path.join(self.tmp, "export")
        return {"Rohbilder/Light/x_%04d_LIGHT.CR2" % i: write(os.path.join(src, "x_%04d_LIGHT.CR2" % i), size + i)
                for i in range(1, n + 1)}

    def test_einstellungen(self):
        p = os.path.join(self.tmp, "cfg", "rechner.json")
        self.assertEqual(rechner.load_config(p), rechner.DEFAULTS)
        rechner.save_config({"url": "http://pc-4090:8090", "token": "t", "live": True}, p)
        self.assertEqual(os.stat(p).st_mode & 0o777, 0o600)          # der Schlüssel steht darin
        self.assertEqual(rechner.load_config(p), {"url": "http://pc-4090:8090", "token": "t", "live": True})
        self.assertEqual(rechner.normalize_url("100.101.102.103:8090/"), "http://100.101.102.103:8090")
        self.assertEqual(rechner.normalize_url(" "), "")
        for bad in ("http://a b:8090", "http://pc/pfad"):
            with self.assertRaises(ValueError):
                rechner.normalize_url(bad)
        self.assertEqual(rechner.remote_session("Kamera", "2026-11-18_M31"), "Kamera_2026-11-18_M31")
        tok = os.path.join(self.tmp, "daten2")
        os.makedirs(tok)
        first = dienst.load_token(tok)
        self.assertGreater(len(first), 20)
        self.assertEqual(dienst.load_token(tok), first)                   # bleibt beim nächsten Start
        self.assertEqual(os.stat(os.path.join(tok, "token")).st_mode & 0o777, 0o600)

    def test_schluessel_und_pfade(self):
        with self.assertRaisesRegex(rechner.RechnerError, "Schlüssel"):
            rechner.Client(self.url, "falsch").status()
        st = self.client.status()
        self.assertEqual((st["name"], st["pixinsight"], st["wbpp"], st["job"]), ("test-pc", True, True, None))
        f = write(os.path.join(self.tmp, "a.CR2"), 10)
        for bad in ("../x.CR2", "a/../../b.CR2", ".versteckt", "a//b.CR2"):
            with self.assertRaises(rechner.RechnerError, msg=bad):
                self.client.put("Kamera_S", bad, f)
        with self.assertRaisesRegex(rechner.RechnerError, "Ungültige Sitzung"):
            self.client.files("../etc")
        self.assertEqual(self.client.files("Kamera_neu"), {})             # noch nichts hochgeladen
        with self.assertRaisesRegex(rechner.RechnerError, "nicht erreichbar"):
            rechner.Client("http://127.0.0.1:9", "x").status(timeout=1)
        self.assertEqual(os.listdir(self.worker.sessions), [])            # nichts angelegt

    def test_abgleich_hoch_und_runter(self):
        wanted = self.lights(3)
        wanted["Rohbilder/Dark/y_0001_DARK.CR2"] = write(os.path.join(self.tmp, "export", "y_DARK.CR2"), 700)
        seen = []
        st = rechner.sync(self.client, "Kamera_S", wanted, delete_prefix="Rohbilder/",
                          progress=lambda *a: seen.append(a))
        total = sum(os.path.getsize(p) for p in wanted.values())
        self.assertEqual((st["uploaded"], st["bytes"], st["deleted"]), (4, total, 0))
        self.assertEqual(seen[-1], (4, 4, total, total))
        remote = self.client.files("Kamera_S")
        self.assertEqual({r: v["size"] for r, v in remote.items()}, {r: os.path.getsize(p) for r, p in wanted.items()})
        p = wanted["Rohbilder/Light/x_0001_LIGHT.CR2"]
        self.assertAlmostEqual(remote["Rohbilder/Light/x_0001_LIGHT.CR2"]["mtime"], os.path.getmtime(p), places=2)
        self.assertEqual(rechner.sync(self.client, "Kamera_S", wanted)["uploaded"], 0)   # schon alles oben
        # geändert, aussortiert, Ergebnis daneben: nur unter Rohbilder/ wird gelöscht
        write(p, 3000)
        self.client.put("Kamera_S", "wbpp_3x2s.xisf", write(os.path.join(self.tmp, "w.xisf"), 50))
        del wanted["Rohbilder/Dark/y_0001_DARK.CR2"]
        st = rechner.sync(self.client, "Kamera_S", wanted, delete_prefix="Rohbilder/")
        self.assertEqual((st["uploaded"], st["deleted"], st["kept"]), (1, 1, 2))
        self.assertEqual(sorted(self.client.files("Kamera_S")),
                         sorted(list(wanted) + ["wbpp_3x2s.xisf"]))
        dest = self.client.get("Kamera_S", "Rohbilder/Light/x_0001_LIGHT.CR2", os.path.join(self.tmp, "zurueck.CR2"))
        with open(dest, "rb") as a, open(p, "rb") as b:
            self.assertEqual(a.read(), b.read())
        self.assertFalse(os.path.exists(dest + ".part"))
        self.client.delete("Kamera_S", "wbpp_3x2s.xisf")
        self.assertNotIn("wbpp_3x2s.xisf", self.client.files("Kamera_S"))

    def test_gleich_gross_aber_geaendert(self):
        """Ein bearbeiteter Stapel ist so groß wie vorher: Die Änderungszeit entscheidet mit."""
        p = write(os.path.join(self.tmp, "wbpp_3x2s.xisf"), 4000, age=600)
        rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": p})
        self.assertEqual(rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": p})["uploaded"], 0)
        write(p, 4000, age=300)
        remote = self.client.files("Kamera_S")
        self.assertEqual(rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": p}, remote=remote)["uploaded"], 1)
        self.assertTrue(rechner.same_file(remote["wbpp_3x2s.xisf"], p))          # auch die Liste kennt die neue Zeit
        with open(p, "rb") as a, open(os.path.join(self.worker.sessions, "Kamera_S", "wbpp_3x2s.xisf"), "rb") as b:
            self.assertEqual(a.read(), b.read())
        self.assertFalse(rechner.same_file(None, p))

    def test_geholter_stapel_geht_nicht_wieder_hoch(self):
        there = write(os.path.join(self.worker.sessions, "Kamera_S", "wbpp_3x2s.xisf"), 4000, age=900)
        here = os.path.join(self.tmp, "wbpp_3x2s.xisf")
        self.client.get("Kamera_S", "wbpp_3x2s.xisf", here, keep_time=True)
        self.assertAlmostEqual(os.path.getmtime(here), os.path.getmtime(there), places=2)
        self.assertEqual(rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": here})["uploaded"], 0)
        self.client.get("Kamera_S", "wbpp_3x2s.xisf", here)                      # sonst: Zeit des Ladens
        self.assertGreater(os.path.getmtime(here), os.path.getmtime(there) + 600)

    def test_neuere_fassung_auf_dem_rechner_bleibt(self):
        """Wer den Stapel auf dem Rechner von Hand bearbeitet hat, verliert das nicht stillschweigend."""
        there = write(os.path.join(self.worker.sessions, "Kamera_S", "wbpp_3x2s.xisf"), 4000)
        here = write(os.path.join(self.tmp, "wbpp_3x2s.xisf"), 4000, age=900)
        with open(there, "rb") as f:
            edited = f.read()
        with self.assertRaisesRegex(rechner.RechnerError, "neuere Fassung von wbpp_3x2s.xisf"):
            rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": here}, keep_newer=True)
        with open(there, "rb") as f:
            self.assertEqual(f.read(), edited)
        write(here, 4000)
        os.utime(here, (time.time() + 60,) * 2)                                  # auf dem Mac neuer: hochladen
        st = rechner.sync(self.client, "Kamera_S", {"wbpp_3x2s.xisf": here}, keep_newer=True)
        self.assertEqual(st["uploaded"], 1)

    def test_gemeinsame_bibliothek(self):
        """Master-Bias und -Darks ablegen, auflisten, holen und löschen; alles andere lehnt der Dienst ab."""
        self.assertEqual(self.client.library(), {"ok": True, "name": "test-pc", "masters": []})
        self.assertEqual(self.client.status()["version"], 2)
        name = "MASTER-DARK_ISO800_30s_-5C_n30_20261226-2100.fits"
        src, seen = master(os.path.join(self.tmp, "hier", name)), []
        os.utime(src, (time.time() - 900,) * 2)
        self.client.put_master("darks/" + name, src, seen.append)
        self.assertEqual(seen[-1], os.path.getsize(src))
        e, = self.client.library()["masters"]
        self.assertEqual((e["id"], e["kind"], e["iso"], e["exposure"], e["temp"], e["n"], e["first"], e["created"]),
                         ("darks/" + name, "dark", 800, 30.0, 20.0, 30, "D1.CR2", "2026-12-26T23:00:00"))
        dest = self.client.get_master("darks/" + name, os.path.join(self.tmp, "dort.fits"), check=calib.check_master)
        with open(dest, "rb") as a, open(src, "rb") as b:
            self.assertEqual(a.read(), b.read())
        self.assertAlmostEqual(os.path.getmtime(dest), os.path.getmtime(src), places=2)
        for bad in ("darks/../../token", "flats/a.fits", "darks/.a.fits", "darks/a.txt", "darks/a\\b.fits", "darks/",
                    "../sitzungen/a.fits"):
            with self.assertRaises(rechner.RechnerError, msg=bad):
                self.client.put_master(bad, src)
        half = write(os.path.join(self.tmp, "halb.fits"), 100)
        with open(src, "rb") as f, open(half, "wb") as g:
            g.write(f.read()[:-20])
        for broken in (half, write(os.path.join(self.tmp, "k.fits"), 9000)):
            with self.assertRaisesRegex(rechner.RechnerError, "FITS"):
                self.client.put_master("darks/kaputt.fits", broken)
        self.assertEqual(os.listdir(self.worker.library.folder("dark")), [name])      # auch keine Reste
        self.assertEqual(sorted(os.listdir(self.worker.data)), ["bibliothek", "sitzungen"])
        with self.assertRaisesRegex(rechner.RechnerError, "Schlüssel"):
            rechner.Client(self.url, "falsch").library()
        self.client.delete_master("darks/" + name)
        self.assertEqual(self.client.library()["masters"], [])
        with self.assertRaisesRegex(rechner.RechnerError, "Nicht vorhanden"):
            self.client.delete_master("darks/" + name)

    def test_alter_dienst_und_abbruch(self):
        """Kennt der Dienst die Bibliothek noch nicht, sagt das Studio das. Nach einem Abbruch bleibt nichts Halbes."""
        def old(handler, method):
            handler._route()
            handler._fail(404, "Unbekannt: %s %s" % (method, handler.path))

        def torn(handler, method):
            handler.send_response(200)
            handler.send_header("Content-Length", "5000")
            handler.end_headers()
            handler.wfile.write(b"x" * 1000)
            handler.close_connection = True
        with mock.patch.object(dienst.Handler, "_handle", old):
            with self.assertRaisesRegex(rechner.RechnerError, "vorige Fassung"):
                self.client.library()
        dest = os.path.join(self.tmp, "ab", "a.fits")
        os.makedirs(os.path.dirname(dest))
        with mock.patch.object(dienst.Handler, "_handle", torn):
            with self.assertRaisesRegex(rechner.RechnerError, "abgebrochen"):
                self.client.get_master("darks/a.fits", dest)
        self.assertEqual(os.listdir(os.path.dirname(dest)), [])

    def test_wackelige_verbindung(self):
        """Halbe, fehlende und fremde Antworten sind immer ein RechnerError – und wait() übersteht sie."""
        def answer(raw, stall=0.0):
            def handle(handler, method):
                handler.wfile.write(raw)
                handler.wfile.flush()
                time.sleep(stall)
                handler.close_connection = True
            return mock.patch.object(dienst.Handler, "_handle", handle)
        half = b'HTTP/1.1 200 OK\r\nContent-Length: 5000\r\n\r\n{"masters": ['
        for raw, stall, text in ((half, 0, "abgebrochen"), (half, 1.0, "abgebrochen"), (b"", 1.0, "nicht erreichbar"),
                                 (b"", 0, "nicht erreichbar"), (b"SSH-2.0-OpenSSH\r\n", 0, "nicht erreichbar"),
                                 (b"HTTP/1.1 200 OK\r\nContent-Length: 6\r\n\r\n<html>", 0, "kein 6D Rechner"),
                                 (b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n[]", 0, "kein 6D Rechner"),
                                 (b"HTTP/1.1 502 Bad\r\nContent-Length: 6\r\n\r\n<html>", 0, "HTTP 502")):
            with self.subTest(raw=raw, stall=stall), answer(raw, stall):
                with self.assertRaisesRegex(rechner.RechnerError, text):
                    self.client.library(timeout=0.3)
        self.worker.jobs["7"] = {"active": False, "error": None}
        whole, asked = dienst.Handler._handle, []

        def shaky(handler, method):
            asked.append(handler.path)
            if len(asked) > 2:
                return whole(handler, method)
            handler.wfile.write(half)
            handler.close_connection = True
        with mock.patch.object(dienst.Handler, "_handle", shaky):
            self.assertFalse(self.client.wait("7", lambda job: None, poll=0.01)["active"])
        self.assertEqual(len(asked), 3)

    def test_vorab_hochladen_waehrend_der_serie(self):
        out = os.path.join(self.tmp, "fotos")
        base = os.path.join(out, "Astro", "2026-11-20_M31")
        old = write(os.path.join(base, "lights", "LIGHT_M31_20261120-2300_ISO800_60s_f4_0001.CR2"), 100, age=60)
        write(os.path.join(base, "lights", "LIGHT_M31_20261120-2301_ISO800_60s_f4_0002.CR2"), 100)  # lädt noch
        write(os.path.join(base, "lights", "LIGHT_M31_20261120-2300_ISO800_60s_f4_0001.JPG"), 100, age=60)
        for i in (1, 2, 3):                                               # Darks einer anderen Nacht
            write(os.path.join(out, "Astro", "2026-11-19_Darks", "darks", "DARK_x_000%d.CR2" % i), 100, age=60)
        wanted = rechner.live_files(out, "2026-11-20_M31", None)          # wie der Export (frame_sets)
        self.assertEqual(sorted(wanted), ["Rohbilder/Dark/x_000%d_DARK.CR2" % i for i in (1, 2, 3)]
                         + ["Rohbilder/Light/M31_20261120-2300_ISO800_60s_f4_0001_LIGHT.CR2"])
        self.assertEqual(wanted["Rohbilder/Light/M31_20261120-2300_ISO800_60s_f4_0001_LIGHT.CR2"], old)
        self.assertEqual(rechner.recent_sessions(out), ["2026-11-19_Darks", "2026-11-20_M31"])
        self.assertEqual(rechner.live_files(out, "2026-11-19_Darks", None), {})    # ohne Lights: gehen mit M31 hoch
        self.assertEqual(rechner.recent_sessions(out, now=time.time() + 13 * 3600), [])
        self.assertEqual(rechner.frame_label("Rohbilder/Dark/a.CR2"), "Darks")

    @unittest.skipUnless(HAS_NUMPY, "braucht numpy (venv) – der Ersatz für PixInsight schreibt XISF")
    def test_wbpp_und_fertig_entwickeln(self):
        with self.assertRaisesRegex(rechner.RechnerError, "Sitzung nicht vorhanden"):
            self.client.start("wbpp", "Kamera_S")
        self.client.put("Kamera_S", "Rohbilder/Dark/d_DARK.CR2", write(os.path.join(self.tmp, "d.CR2"), 10))
        with self.assertRaisesRegex(rechner.RechnerError, "Keine Lights"):
            self.client.start("wbpp", "Kamera_S")
        rechner.sync(self.client, "Kamera_S", self.lights(3))
        seen = []
        job = self.client.wait(self.client.start("wbpp", "Kamera_S"), seen.append, poll=0.05)
        self.assertIsNone(job["error"], job)
        self.assertEqual((job["result"], job["freed"], job["warnings"]), ("wbpp_3x2s.xisf", 5000,
                                                                          ["Astrometrie: 1 failed"]))
        self.assertEqual(len(job["steps"]), 4)
        self.assertTrue(seen)
        remote = self.client.files("Kamera_S")
        self.assertIn("wbpp_3x2s.xisf", remote)
        self.assertFalse(any(r.startswith("wbpp/calibrated") for r in remote))     # Zwischenbilder gelöscht
        job = self.client.wait(self.client.start("finish", "Kamera_S", "wbpp_3x2s.xisf"), lambda j: None, poll=0.05)
        self.assertEqual(job["results"], ["wbpp_3x2s_fertig-pi.jpg", "wbpp_3x2s_fertig-pi.tif"])
        self.assertEqual(self.client.status()["job"], None)
        self.assertNotIn(gallery.PI_DENOISE_STEP, job["steps"])
        # mit MLDenoise-Modell in <daten>/modelle: Entrauschen gehört zum Fertig-Entwickeln
        self.assertIsNone(self.client.status()["mldenoise"])
        write(os.path.join(self.worker.models, "MLDenoise_v42.xmlm"), 10)
        self.assertEqual(self.client.status()["mldenoise"], "MLDenoise_v42.xmlm")
        job = self.client.wait(self.client.start("finish", "Kamera_S", "wbpp_3x2s.xisf"), lambda j: None, poll=0.05)
        self.assertEqual((job["error"], job["warnings"], job["index"]), (None, [], 5))
        self.assertIn(gallery.PI_DENOISE_STEP, job["steps"])
        write(os.path.join(self.worker.models, "MLDenoise_voll_v43.xmlm"), 10)   # Grafikspeicher voll: Warnung
        job = self.client.wait(self.client.start("finish", "Kamera_S", "wbpp_3x2s.xisf"), lambda j: None, poll=0.05)
        self.assertEqual((job["error"], job["warnings"]), (None, ["Entrauschen übersprungen: out of memory"]))
        self.assertEqual(len(job["results"]), 2)                                # das Bild gibt es trotzdem
        self.client.put("Kamera_S", "kaputt.xisf", write(os.path.join(self.tmp, "k.xisf"), 10))
        job = self.client.wait(self.client.start("finish", "Kamera_S", "kaputt.xisf"), lambda j: None, poll=0.05)
        self.assertEqual(job["error"], "PixInsight: Bild kaputt")
        with self.assertRaisesRegex(rechner.RechnerError, "Nicht vorhanden"):
            self.client.start("finish", "Kamera_S", "gibt-es-nicht.xisf")

    def test_ein_auftrag_zur_zeit(self):
        def slow(command, handle):
            time.sleep(0.6)
        self.worker.run = slow
        rechner.sync(self.client, "Kamera_S", self.lights(1))
        first = self.client.start("wbpp", "Kamera_S")
        self.assertTrue(self.client.status()["job"]["active"])
        with self.assertRaisesRegex(rechner.RechnerError, "Es läuft schon"):
            self.client.start("wbpp", "Kamera_S")
        job = self.client.wait(first, lambda j: None, poll=0.05)
        self.assertIn("kein Master-Light", job["error"])                 # der langsame Ersatz schreibt nichts


if __name__ == "__main__":
    unittest.main()
