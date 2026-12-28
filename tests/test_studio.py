"""Tests für 6D Studio – laufen ohne Kamera.

Ausführen:  python3 -m unittest discover -s tests -v
"""
import datetime
import importlib.util
import inspect
import os
import re
import shutil
import struct
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["OUT"] = tempfile.mkdtemp(prefix="6d-studio-test-")   # keine Testdateien in ~/Pictures
os.environ["RECHNER_CONFIG"] = os.path.join(tempfile.mkdtemp(), "rechner.json")   # keine Test-Masters auf dem echten
_spec = importlib.util.spec_from_file_location("studio", os.path.join(ROOT, "studio", "6d-studio.py"))
studio = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["6d-studio", "192.0.2.1"]
_spec.loader.exec_module(studio)
sys.argv = _argv


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def record(typ, payload=b""):
    """Ein Canon-GetEvent-Datensatz: Länge, Typ, Nutzdaten."""
    return struct.pack("<II", 8 + len(payload), typ) + payload


class FakeOp:
    def __init__(self, data, rc=studio.RC_OK):
        self.rc, self.result = rc, data


def make_studio(test):
    """Studio-Objekt ohne Kameraverbindung; interne Sockets werden nach dem Test geschlossen."""
    s = studio.Studio()
    test.addCleanup(s.wake_r.close)
    test.addCleanup(s.wake_w.close)
    return s


class TestWerte(unittest.TestCase):
    """Canon-Codes → Anzeige. Die Codes in Klammern wurden an der echten 6D beobachtet."""

    def test_iso(self):
        self.assertEqual(studio.fmt_iso(0), "Auto")
        self.assertEqual(studio.fmt_iso(0x48), "100")
        self.assertEqual(studio.fmt_iso(0x70), "3200")      # 6D: 0x70
        self.assertEqual(studio.fmt_iso(0x80), "12800")
        self.assertEqual(studio.fmt_iso(0x4B), "125")

    def test_blende(self):
        self.assertEqual(studio.fmt_aperture(0x38), "f/8")   # 6D: 0x38
        self.assertEqual(studio.fmt_aperture(0x10), "f/1.4")
        self.assertEqual(studio.fmt_aperture(0x20), "f/2.8")
        self.assertEqual(studio.fmt_aperture(0), "–")

    def test_zeit(self):
        self.assertEqual(studio.fmt_shutter(0x0C), "Bulb")
        self.assertEqual(studio.fmt_shutter(0x10), '30"')
        self.assertEqual(studio.fmt_shutter(0x38), '1"')
        self.assertEqual(studio.fmt_shutter(0x6D), "1/100")  # 6D: 0x6d
        self.assertEqual(studio.fmt_shutter(0x98), "1/4000")

    def test_zeit_in_sekunden(self):
        self.assertEqual(studio.shutter_seconds(0x98), 1 / 4000)     # nicht 1/4096
        self.assertEqual(studio.shutter_seconds(0x10), 30)
        self.assertIsNone(studio.shutter_seconds(0x0C))              # Bulb

    def test_dauer(self):
        self.assertEqual(studio.fmt_duration(75), "1:15")
        self.assertEqual(studio.fmt_duration(3725), "1:02:05")


class TestProtokoll(unittest.TestCase):
    def test_jpeg_aus_bloecken(self):
        jpeg = b"\xff\xd8bild\xff\xd9"
        data = struct.pack("<II", 8 + len(jpeg), 1) + jpeg + struct.pack("<II", 12, 4) + b"meta"
        self.assertEqual(studio.extract_jpeg(data), jpeg)

    def test_jpeg_fallback(self):
        self.assertEqual(studio.extract_jpeg(b"xx\xff\xd8abc\xff\xd9yy"), b"\xff\xd8abc\xff\xd9")

    def test_device_info(self):
        def pstr(s):
            s += "\0"
            return bytes([len(s)]) + s.encode("utf-16-le")

        def arr(vals):
            return struct.pack("<I", len(vals)) + b"".join(struct.pack("<H", v) for v in vals)

        d = struct.pack("<HIH", 100, 0xB, 100) + pstr("") + struct.pack("<H", 0)
        d += arr([0x1001, 0x9128, 0x9153]) + arr([]) + arr([]) + arr([]) + arr([])
        d += pstr("Canon Inc.") + pstr("Canon EOS 6D")
        ops, model = studio.parse_device_info(d)
        self.assertEqual(model, "Canon EOS 6D")
        self.assertIn(0x9128, ops)


class TestEreignisse(unittest.TestCase):
    def setUp(self):
        self.s = make_studio(self)

    def test_werte_und_listen(self):
        data = record(studio.E_PROP_VALUE, struct.pack("<II", studio.P_ISO, 0x70))
        data += record(studio.E_AVAIL_LIST, struct.pack("<IIIIII", studio.P_ISO, 3, 3, 0x48, 0x50, 0x70))
        data += record(studio.E_PROP_VALUE, struct.pack("<II", studio.P_AEMODE, 4))
        data += record(0)
        self.s.on_events(FakeOp(data))
        self.assertEqual(self.s.props[studio.P_ISO], 0x70)
        self.assertEqual(self.s.avail[studio.P_ISO], [0x48, 0x50, 0x70])
        self.assertTrue(self.s.is_bulb_mode())

    def test_neues_bild_6d(self):
        """Die 6D meldet neue Bilder mit 0xC181 (ObjectAddedEx)."""
        self.s.on_events(FakeOp(record(0xC181, struct.pack("<I", 0x9001) + b"\0" * 36)))
        self.assertEqual(self.s.downloads.get_nowait(), (0x9001, False, None))   # (Handle, Transfer, Serienbild)

    def test_neues_bild_gehoert_zur_serie(self):
        frame = {"handles": []}
        self.s.pending_frame = frame
        self.s.on_events(FakeOp(record(0xC181, struct.pack("<I", 0x9003) + b"\0" * 36)))
        self.assertEqual(frame["handles"], [0x9003])
        self.assertIs(self.s.downloads.get_nowait()[2], frame)

    def test_kein_download_wenn_aus(self):
        self.s.autodownload = False
        self.s.on_events(FakeOp(record(0xC181, struct.pack("<I", 0x9002) + b"\0" * 36)))
        self.assertTrue(self.s.downloads.empty())

    def test_abschaltwarnung_haelt_wach(self):
        self.s.on_events(FakeOp(record(studio.E_WILL_SHUTDOWN)))
        self.assertEqual([op.code for op in self.s.internal_queue], [studio.KEEP_DEVICE_ON])

    def test_speicherort_karte(self):
        data = record(studio.E_PROP_VALUE, struct.pack("<II", studio.P_CAPTURE_DEST, studio.DEST_PC))
        data += record(studio.E_AVAIL_LIST, struct.pack("<IIIII", studio.P_CAPTURE_DEST, 3, 2, 1, studio.DEST_PC))
        self.s.on_events(FakeOp(data))
        op = self.s.internal_queue[-1]
        self.assertEqual(op.code, studio.SET_PROP)
        self.assertEqual(struct.unpack("<III", op.data), (12, studio.P_CAPTURE_DEST, 1))

    def test_kaputte_daten_brechen_nicht(self):
        self.s.on_events(FakeOp(struct.pack("<II", 4, 0xC189) + b"xx"))
        self.s.on_events(FakeOp(struct.pack("<II", 999, 0xC189)))


class TestNamenskonvention(unittest.TestCase):
    astro = studio.astro

    def test_objektname(self):
        self.assertEqual(self.astro.safe_name("Milchstraße über Öhringen!"), "Milchstrasse-ueber-Oehringen")
        self.assertEqual(self.astro.safe_name("  M 31 / Andromeda "), "M-31-Andromeda")
        self.assertEqual(self.astro.safe_name(""), "Ziel")

    def test_belichtung(self):
        self.assertEqual(self.astro.exposure_tag(30), "30s")
        self.assertEqual(self.astro.exposure_tag(2.5), "2.5s")
        self.assertEqual(self.astro.exposure_tag(1 / 4000), "1-4000s")
        self.assertEqual(self.astro.exposure_tag(None), "auto")

    def test_nacht_wechselt_mittags(self):
        import datetime
        ts = datetime.datetime(2026, 11, 19, 1, 30).timestamp()      # nach Mitternacht
        self.assertEqual(self.astro.night_date(ts), "2026-11-18")
        ts = datetime.datetime(2026, 11, 19, 13, 0).timestamp()      # nach Mittag
        self.assertEqual(self.astro.night_date(ts), "2026-11-19")

    def test_dateiname(self):
        import datetime
        ts = datetime.datetime(2026, 11, 18, 23, 14, 5).timestamp()
        self.assertEqual(self.astro.frame_name("light", "Milchstraße", ts, "3200", 30, "f/2.8", 7),
                         "LIGHT_Milchstrasse_20261118-231405_ISO3200_30s_f2.8_0007")
        self.assertEqual(self.astro.frame_name("bias", "Orion", ts, "3200", 1 / 4000, "–", 12),
                         "BIAS_Orion_20261118-231405_ISO3200_1-4000s_f--_0012")

    def test_naechste_nummer(self):
        d = tempfile.mkdtemp()
        for n in ("LIGHT_X_1_ISO100_30s_f2_0001.CR2", "LIGHT_X_1_ISO100_30s_f2_0001.JPG",
                  "LIGHT_X_2_ISO100_30s_f2_0012.CR2", "DARK_X_1_ISO100_30s_f2_0040.CR2", "notiz.txt"):
            open(os.path.join(d, n), "w").close()
        self.assertEqual(self.astro.next_index(d, "light"), 13)
        self.assertEqual(self.astro.next_index(d, "bias"), 1)
        self.assertEqual(self.astro.next_index(os.path.join(d, "fehlt"), "light"), 1)


class TestOberflaeche(unittest.TestCase):
    """Seite und Studio passen zusammen: Die Seite ist immer die neue, das Studio erst nach dem Neustart."""

    def test_adressen_und_version(self):
        with open(studio.INDEX_HTML, encoding="utf-8") as f:
            page = f.read()
        reads = set(re.findall(r'"(/api/[^"]+)"', inspect.getsource(studio.Handler.do_GET)))
        self.assertEqual(set(re.findall(r"/api/[a-z0-9./]+", page)) - reads - set(studio.Handler.ACTIONS), set())
        self.assertEqual([m for m in studio.Handler.ACTIONS.values() if not hasattr(studio.Studio, m)], [])
        self.assertEqual(re.findall(r"const API = (\d+);", page), [str(studio.API)])


@unittest.skipIf(studio.imaging.missing(), "numpy/rawpy fehlen")
class TestNachstacken(unittest.TestCase):
    """„Einlesen“, während schon ein Stapel läuft: dazu, oder den laufenden beenden und neu beginnen."""

    def test_dazu_oder_neu(self):
        for session, n in (("2026-12-01_A", 2), ("2026-12-01_B", 1)):
            folder = os.path.join(studio.ASTRO_DIR, session, "lights")
            os.makedirs(folder)
            for i in range(n):
                open(os.path.join(folder, "%s%d.CR2" % (session[-1], i)), "wb").close()
        st, read = make_studio(self), {"session": "2026-12-01_A"}
        with mock.patch.object(studio.livestack.LiveStack, "_start"):          # ohne Rechenthread
            st.act_live_folder(read)
            first = st.live
            self.assertEqual((len(first.items), first.out_dir.split(os.sep)[-2]), (2, "2026-12-01_A"))
            with self.assertRaisesRegex(studio.CameraError, "schon im Stapel"):
                st.act_live_folder(read)
            st.act_live_folder({"session": "2026-12-01_B"})
            self.assertEqual((st.live is first, len(first.items)), (True, 3))  # dazu
            st.act_live_folder({"session": "2026-12-01_B", "fresh": True})
            self.assertEqual((first.active, len(first.items)), (False, 3))     # der alte wird fertig und gespeichert
            self.assertEqual((len(st.live.items), st.live.out_dir.split(os.sep)[-2]), (1, "2026-12-01_B"))


@unittest.skipIf(studio.imaging.missing(), "numpy/rawpy fehlen")
class TestGemeinsameMasters(unittest.TestCase):
    """Bias und Darks auf dem Rechner: Der Live-Stack bietet sie an, neue legt das Studio dort ab. Der Dienst läuft im
    selben Prozess, die RAWs kommen vom Sensor-Simulator."""

    @classmethod
    def setUpClass(cls):
        cls.sim, cls.dienst = load("sim6d_st", "sim", "sim6d.py"), load("dienst_st", "rechner", "6d-rechner.py")
        cls.dienst.log = lambda text: None
        cls.sensor, cls.sterne = cls.sim.Sensor(), cls.sim.make_stars()

    def setUp(self):
        shutil.rmtree(studio.ASTRO_DIR, ignore_errors=True)
        self.addCleanup(shutil.rmtree, studio.ASTRO_DIR, True)
        daten = tempfile.mkdtemp(prefix="6d-gemeinsam-")
        self.addCleanup(shutil.rmtree, daten, True)
        self.worker = self.dienst.Worker(daten, None, name="pc-test", prefix=[])
        self.httpd = self.dienst.serve(self.worker, "geheim", "127.0.0.1", 0)
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        self.st = make_studio(self)
        self.addCleanup(self.st.act_rechner_config, {"url": ""})
        self.logs = []
        self.st.log = lambda *a: self.logs.append(" ".join(map(str, a)))
        info = self.st.act_rechner_config({"url": "127.0.0.1:%d" % self.httpd.server_address[1], "token": "geheim"})
        self.assertTrue(info["rechner"]["ok"])

    def raws(self, session, kind, n, seconds, temp):
        folder, sky = os.path.join(studio.ASTRO_DIR, session, kind), kind == "lights"
        os.makedirs(folder, exist_ok=True)
        out, panel = [], tuple(5000 * c for c in self.sim.PANEL_COLOR) if kind == "flats" else None
        for i in range(n):
            stars = self.sim.sky_stars(self.sterne, i * 120) if sky else []
            px = self.sensor.frame(seconds, 1600, temp, sky=(4, 9, 6.3) if sky else None, stars=stars, sigma=1.2,
                                   panel=panel)
            t = datetime.datetime(2026, 12, 20, 22, 0) + datetime.timedelta(seconds=i * 120)
            out.append(os.path.join(folder, "%s_%04d.CR2" % (kind[0].upper(), i)))
            with open(out[-1], "wb") as f:
                f.write(self.sim.dng_bytes(px, {"exposure": seconds, "iso": 1600, "temp": temp,
                                                "time": t.strftime("%Y:%m:%d %H:%M:%S")}))
        return out

    def there(self, kind, seconds, temp, n=3):
        """Master, den ein anderes Studio auf dem Rechner abgelegt hat."""
        frames = [(p, studio.imaging.read_meta(p)) for p in self.raws("weg", kind + "s", n, seconds, temp)]
        e = studio.calib.build_master(self.worker.library, kind, frames, log=lambda *a: None, source="2026-12-20_Mac")
        shutil.rmtree(os.path.join(studio.ASTRO_DIR, "weg"))
        return e

    def wait(self, ready, timeout=60):
        end = time.time() + timeout
        while not ready() and time.time() < end:
            time.sleep(0.05)
        self.assertTrue(ready(), (self.st.shared_job, self.st.live and self.st.live.status(), self.logs[-8:]))

    def fetched(self):
        self.wait(lambda: self.st.shared_job and not self.st.shared_job["active"])
        self.assertIsNone(self.st.shared_job["error"])

    def test_live_stack_bietet_an_und_holt(self):
        dark, bias = self.there("dark", 30, 12.0), self.there("bias", 1 / 4000, 12.0)
        self.raws("2026-12-20_M31", "lights", 3, 30, 12.0)
        st = self.st
        st.act_live_folder({"session": "2026-12-20_M31", "flat": "none"})
        self.wait(lambda: len(st.live.status()["offers"]) == 2)
        L = st.live.status()
        self.assertEqual((L["calib"]["dark"], L["calib"]["bias"]), (None, None))
        self.assertEqual([(o["kind"], o["remote"], o["instead"]) for o in L["offers"]],
                         [("bias", True, None), ("dark", True, None)])
        self.assertIn("Darks passen: 3 × ISO 1600 · 30 s · 12 °C vom 20.12.2026", L["offers"][1]["text"])
        self.assertEqual(st.library.list(), [])                          # ohne Zustimmung wird nichts kopiert
        info = st.shared_info()
        self.assertEqual((info["ok"], info["name"], info["total"], info["only_here"]), (True, "pc-test", 2, []))
        self.assertEqual([s["id"] for s in info["sets"]], ["rechner:" + bias["id"], "rechner:" + dark["id"]])
        st.act_shared_fetch({"ids": [o["id"] for o in L["offers"]], "use": True})
        self.fetched()
        st.act_live_stop({})
        self.wait(lambda: st.live.status()["done"])
        L = st.live.status()
        self.assertEqual((L["calib"]["dark"], L["calib"]["bias"], L["frames"]), (dark["name"], bias["name"], 3))
        self.assertTrue(all("k" in h for h in L["history"]), L["history"])
        self.assertEqual(L["offers"], [])
        for e in (dark, bias):
            with open(st.library.path(e["id"]), "rb") as a, open(self.worker.library.path(e["id"]), "rb") as b:
                self.assertEqual(a.read(), b.read())
        info = st.shared_info()
        self.assertEqual((info["sets"], info["total"], info["only_here"]), ([], 2, []))
        self.assertNotIn("geheim", str(info) + str(st.snapshot()))

    def test_wackelige_verbindung(self):
        """Bricht die Antwort des Rechners mittendrin ab (WLAN, Mobilfunk), bietet der Live-Stack trotzdem an, was hier
        liegt, und die Karte nennt den Grund."""
        def torn(handler, method):
            handler.send_response(200)
            handler.send_header("Content-Length", "5000")
            handler.end_headers()
            handler.wfile.write(b'{"masters": [')
            handler.close_connection = True
        self.there("dark", 30, 12.0)
        self.raws("2026-12-20_M31", "lights", 3, 30, 12.0)
        self.raws("2026-12-20_M31", "flats", 3, 0.05, 12.0)
        st = self.st
        st._shared_changed()
        with mock.patch.object(self.dienst.Handler, "_handle", torn):
            st.act_live_folder({"session": "2026-12-20_M31"})
            self.wait(lambda: st.live.frames == 3 and not st.live.looking)
            L = st.live.status()
            offers = [(o["kind"], bool(o.get("remote"))) for o in L["offers"]]
            self.assertEqual(offers, [("flat", False)], L["offer_text"])
            self.assertIn("abgebrochen", st.shared_info()["error"])

    def test_neue_masters_ablegen_und_ersetzen(self):
        st, there = self.st, self.worker.library
        paths = self.raws("2026-12-20_Darks", "darks", 4, 30, 12.0)
        self.raws("2026-12-20_Darks", "flats", 3, 0.05, 12.0)
        self.assertEqual(st.build_masters(), 2)
        self.wait(lambda: len(there.list()) == 1 and not st.shared_job["active"])     # das Flat bleibt hier
        self.assertEqual(len(st.library.list()), 2)
        first, = there.list()
        self.assertEqual((first["kind"], first["n"]), ("dark", 4))
        self.assertEqual(st.shared_info()["only_here"], [])
        fremd = os.path.join(there.folder("dark"), "von-siril.fits")                  # ohne unsere Angaben im Kopf
        studio.imaging.write_fits(fremd, studio.imaging.np.zeros((4, 6), "f4"), [("ISOSPEED", 1600, "")])
        os.remove(paths[-1])                                                           # aussortiert: Master neu
        time.sleep(1.1)                                                                # DATE im Kopf hat ganze Sekunden
        st.build_masters()
        self.wait(lambda: [e["n"] for e in there.list() if e["first"]] == [3] and not st.shared_job["active"])
        self.assertTrue(os.path.exists(fremd))
        # Rechner aus: Der Master bleibt hier und lässt sich später ablegen
        with mock.patch.object(st, "rechner_cfg", dict(st.rechner_cfg, url="http://127.0.0.1:9")):
            self.raws("2026-12-21_Bias", "biases", 3, 1 / 4000, 12.0)           # entsteht nebenbei: für das Flat
            st.build_masters()
            self.wait(lambda: st.shared_job["error"] and not st.shared_job["active"])
            self.assertIn("nicht erreichbar", st.shared_info()["error"])
            with self.assertRaisesRegex(studio.CameraError, "nicht erreichbar"):
                st.act_shared_push({})
        self.assertEqual(len(st.shared_info()["only_here"]), 1)
        self.assertTrue(st.shared_info()["only_here"][0].startswith("Bias: 3 × ISO 1600"))
        with mock.patch.object(st, "_simulated", lambda: True):                        # erfundene Masters nie
            self.assertEqual(st.shared_info()["only_here"], [])
            with self.assertRaisesRegex(studio.CameraError, "Simulator"):
                st.act_shared_push({})
        self.assertEqual(st.act_shared_push({}), {"count": 1})
        self.wait(lambda: len(there.list()) == 3 and not st.shared_job["active"])
        with self.assertRaisesRegex(studio.CameraError, "schon auf dem Rechner"):
            st.act_shared_push({})
        # hier gelöscht, dort noch da: wieder zu holen; dort gelöscht: weg
        bias = next(e for e in there.list() if e["kind"] == "bias")
        st.library.delete(bias["id"])
        shutil.rmtree(os.path.join(studio.ASTRO_DIR, "2026-12-21_Bias"))
        self.assertIn("rechner:" + bias["id"], [s["id"] for s in st.shared_info()["sets"]])
        st.act_shared_fetch({"ids": ["rechner:" + bias["id"]]})
        self.fetched()
        self.assertIsNotNone(st.library.get(bias["id"]))
        st.act_shared_remove({"id": "rechner:" + bias["id"]})
        self.assertIsNone(there.get(bias["id"]))
        for bad in ("rechner:" + bias["id"], "darks/../../x.fits"):
            with self.assertRaisesRegex(studio.CameraError, "nicht mehr"):
                st.act_shared_fetch({"ids": [bad]})

    def test_simulator_ablage(self):
        with mock.patch.object(self.st, "gallery_roots", lambda: [{"key": "studio", "label": "Simulator",
                                                                   "path": studio.OUT}]):
            self.assertTrue(self.st._simulated())
        self.assertFalse(self.st._simulated())


class TestLupe(unittest.TestCase):
    def test_position_mitte_und_rand(self):
        s = make_studio(self)
        s.zoom_center = [0.5, 0.5]
        self.assertEqual(s.zoom_xy(10), (2462, 1641))
        s.zoom_center = [0.0, 1.0]
        x, y = s.zoom_xy(10)
        self.assertEqual(x, 0)
        self.assertEqual(y, int(studio.ZOOM_H - studio.ZOOM_H / 10))


if __name__ == "__main__":
    unittest.main()
