"""Integrationstests: 6D Studio gegen die simulierte Kamera (sim/sim6d.py) – ohne echte 6D.

Prüft den kompletten Weg: Anmeldung, Ereignisse, Einstellungen, Livebild, Lupe, Fokus, Bulb mit
Download, Zugang für gphoto2 (Session-Vortäuschung) und automatisches Wiederverbinden.
Dauer ~15 s.  Ausführen:  python3 -m unittest tests.test_simulator -v
"""
import base64
import importlib.util
import os
import shutil
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["OUT"] = tempfile.mkdtemp(prefix="6d-sim-test-")
os.environ["CAM_MODE"] = "wlan"                                       # Simulator über PTP/IP, nicht die gemerkte Art
os.environ["GPHOTO_DIR"] = tempfile.mkdtemp(prefix="6d-sim-gphoto-")  # ~/.gphoto bleibt unberührt
os.environ["MODEL_DIR"] = tempfile.mkdtemp(prefix="6d-sim-modelle-")  # kein MLDenoise-Modell aus ~/.config


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [rel]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


os.environ["RECHNER_CONFIG"] = os.path.join(tempfile.mkdtemp(), "rechner.json")   # nicht die echten Einstellungen
sys.path.insert(0, os.path.join(ROOT, "tests"))
import fake_pixinsight  # noqa: E402

studio = load("studio_mit_sim", "studio/6d-studio.py")
sim = load("sim6d", "sim/sim6d.py")


def wait_for(cond, timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.05)
    return False


def recv_packet(s):
    hdr = b""
    while len(hdr) < 8:
        hdr += s.recv(8 - len(hdr))
    length = struct.unpack_from("<I", hdr)[0]
    rest = b""
    while len(rest) < length - 8:
        rest += s.recv(length - 8 - len(rest))
    return hdr + rest


@unittest.skipUnless(sys.platform == "darwin" or studio.imaging.Image, "braucht sips (macOS) oder Pillow (venv)")
class TestStudioMitSimulator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args = sim.parse_args(["--port", "0", "--init-delay", "0.3", "--restart-delay", "0.5",
                               "--mbps", "0", "--quiet"])
        cls.cam = sim.Camera(args)
        cls.server = sim.Server(cls.cam, args)
        cls.server.start()
        studio.CAM_IP, studio.CAM_PORT, studio.GPHOTO_PORT = "127.0.0.1", cls.server.port, 0
        cls.st = studio.Studio()
        cls.logs = []
        cls.st.log = lambda *a: cls.logs.append(" ".join(str(x) for x in a))
        threading.Thread(target=cls.st.camera_thread, args=(b"\x11" * 16, "test"), daemon=True).start()
        threading.Thread(target=cls.st.download_worker, daemon=True).start()
        if not wait_for(lambda: cls.st.connected and studio.P_ISO in cls.st.props, 15):
            raise RuntimeError("Studio verbindet sich nicht mit dem Simulator:\n" + "\n".join(cls.logs))

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def test_1_anmeldung_und_werte(self):
        st = self.st
        self.assertEqual(st.model, "Canon EOS 6D")
        self.assertIn(studio.RELEASE_ON, st.supported)
        self.assertNotIn(studio.BULB_START, st.supported)
        self.assertEqual(studio.fmt_iso(st.props[studio.P_ISO]), "3200")
        self.assertGreater(len(st.avail[studio.P_ISO]), 20)
        self.assertTrue(st.is_bulb_mode())
        # Speicherort „nur Computer“ (4) wird auf die Karte umgestellt
        self.assertTrue(wait_for(lambda: self.cam.props[sim.P_DEST] == 1, 5))

    def test_2_einstellungen(self):
        self.st.act_set({"prop": "iso", "value": 0x58})
        self.assertEqual(self.cam.props[sim.P_ISO], 0x58)
        self.assertTrue(wait_for(lambda: self.st.props[studio.P_ISO] == 0x58, 3))
        with self.assertRaises(studio.CameraError):
            self.st.act_set({"prop": "iso", "value": 0x47})           # gibt es nicht
        with self.assertRaises(studio.CameraError):
            self.st.act_set({"prop": "shutter", "value": 0x70})       # im Modus B nicht möglich

    def test_3_livebild_lupe_fokus(self):
        st, cam = self.st, self.cam
        st.act_liveview({"on": True})
        self.assertTrue(wait_for(lambda: st.frame_seq > 2, 5))
        self.assertTrue(st.frame.startswith(b"\xff\xd8"))
        st.act_zoom({"level": 10, "x": 0.53, "y": 0.47})
        self.assertEqual(cam.zoom, 10)
        self.assertEqual(cam.zoom_pos, st.zoom_xy(10))
        before = cam.zoom_pos
        st.act_zoommove({"dx": 1, "dy": 0})
        self.assertGreater(cam.zoom_pos[0], before[0])
        focus = cam.focus
        st.act_focus({"step": -2})
        self.assertEqual(cam.focus, focus - 8)
        st.act_zoom({"level": 1})
        st.act_liveview({"on": False})
        self.assertEqual(cam.props[sim.P_EVF_OUT], 0)

    def test_4_bulb_mit_download(self):
        st = self.st
        n = len(st.photos)
        st.act_bulb_start({"seconds": 0})
        self.assertIsNotNone(st.bulb)
        with self.assertRaises(studio.CameraError):
            st.act_bulb_start({})                                     # läuft schon
        time.sleep(0.5)
        st.act_bulb_stop({})
        self.assertIsNone(st.bulb)
        self.assertTrue(wait_for(lambda: len(st.photos) > n, 20), "\n".join(self.logs[-10:]))
        photo = st.photos[0]
        self.assertTrue(os.path.isfile(os.path.join(studio.OUT, photo["name"])))
        self.assertTrue(photo["preview"] and os.path.isfile(os.path.join(studio.PREVIEW_DIR, photo["preview"])))

    def test_5_bulb_auto_stopp(self):
        st = self.st
        n = len(st.photos)
        st.act_bulb_start({"seconds": 1})
        self.assertTrue(wait_for(lambda: st.bulb is None, 4))
        self.assertTrue(wait_for(lambda: len(st.photos) > n, 20))

    def test_6_gphoto2_zugang(self):
        """gphoto2 öffnet/schließt eine Session – das darf die Kamera nie erreichen."""
        c = socket.create_connection(("127.0.0.1", self.st.gphoto_port), timeout=10)
        body = b"\x22" * 16 + "gphoto\0".encode("utf-16-le") + struct.pack("<HH", 0, 1)
        c.sendall(struct.pack("<II", 8 + len(body), 1) + body)
        ack = recv_packet(c)
        self.assertEqual(struct.unpack_from("<I", ack, 4)[0], studio.INIT_CMD_ACK)
        e = socket.create_connection(("127.0.0.1", self.st.gphoto_port), timeout=10)
        e.sendall(struct.pack("<III", 12, 3, struct.unpack_from("<I", ack, 8)[0]))
        self.assertEqual(struct.unpack_from("<I", recv_packet(e), 4)[0], studio.INIT_EVT_ACK)

        def op(code, tid, *params):
            b = struct.pack("<IHI", 1, code, tid) + b"".join(struct.pack("<I", p) for p in params)
            c.sendall(struct.pack("<II", 8 + len(b), 6) + b)
            while True:
                p = recv_packet(c)
                if struct.unpack_from("<I", p, 4)[0] == 7:
                    return struct.unpack_from("<HI", p, 8)

        self.assertEqual(op(0x1002, 0, 1), (studio.RC_OK, 0))     # OpenSession – vom Studio beantwortet
        self.assertEqual(op(0x1001, 1), (studio.RC_OK, 1))        # GetDeviceInfo – Transaktion zurückgerechnet
        self.assertEqual(op(0x1003, 2), (studio.RC_OK, 2))        # CloseSession – vom Studio beantwortet
        c.close()
        e.close()
        self.assertEqual(self.cam.session, "open")
        self.st.act_set({"prop": "aperture", "value": 0x38})     # Session funktioniert weiter
        self.assertEqual(self.cam.props[sim.P_APERTURE], 0x38)

    def test_7_wiederverbinden(self):
        st = self.st
        self.server.drop()                                         # WLAN-Abbruch
        self.assertTrue(wait_for(lambda: not st.connected, 5))
        self.assertTrue(wait_for(lambda: st.connected, 15), "\n".join(self.logs[-10:]))
        self.assertTrue(wait_for(lambda: studio.P_AEMODE in st.props, 5))

    # ---------- Serien für Stacking
    def run_series(self, timeout=60, **body):
        self.st.act_series_start(body)
        self.assertTrue(wait_for(lambda: not self.st.series_active(), timeout), "\n".join(self.logs[-12:]))
        self.assertTrue(wait_for(lambda: self.st.downloads.empty() and not self.st.downloading, 30))
        time.sleep(0.3)
        return self.st.series

    def csv_rows(self, s):
        import csv
        with open(os.path.join(os.path.dirname(s["folder"]), "serie.csv"), encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_8_serie_lights_mit_download(self):
        s = self.run_series(type="light", target="Milchstraße", count=3, exposure=1, pause=0.2, download=True)
        self.assertEqual((s["done"], s["error"]), (3, None))
        self.assertTrue(s["folder"].endswith("_Milchstrasse/lights"))
        files = sorted(os.listdir(s["folder"]))
        self.assertEqual(len(files), 3, files)
        for i, name in enumerate(files, s["first"]):
            self.assertRegex(name, r"^LIGHT_Milchstrasse_\d{8}-\d{6}_ISO\d+_1s_f[\d.]+_%04d\.JPG$" % i)
        rows = [r for r in self.csv_rows(s) if r["typ"] == "Light"]
        self.assertEqual([r["geladen"] for r in rows[-3:]], ["ja"] * 3)
        self.assertAlmostEqual(float(rows[-1]["belichtung_ist_s"]), 1.0, delta=0.5)

    def test_9_serie_bias_im_modus_m(self):
        st, cam = self.st, self.cam
        cam.set_mode("M")
        self.assertTrue(wait_for(lambda: not st.is_bulb_mode() and st.avail.get(studio.P_SHUTTER), 5))
        try:
            s = self.run_series(type="bias", target="Milchstraße", count=3, pause=0, download=False)
            self.assertEqual(s["done"], 3)
            self.assertEqual(cam.props[sim.P_SHUTTER], max(sim.SHUTTER_CODES))     # kürzeste Zeit gestellt
            self.assertEqual(os.listdir(s["folder"]), [])                           # bleibt auf der Karte
            rows = [r for r in self.csv_rows(s) if r["typ"] == "Bias"]
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(r["geladen"].startswith("nein") and r["kameradatei"].startswith("IMG_")
                                for r in rows))
            self.assertTrue(all("_1-4000s_" in r["datei"] for r in rows))
        finally:
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))

    def test_10_serie_stopp_nach_diesem_bild(self):
        st = self.st
        st.act_series_start({"type": "dark", "target": "Test", "count": 5, "exposure": 2, "pause": 0,
                             "download": False})
        self.assertTrue(wait_for(lambda: st.series["phase"] == "belichtet", 5))
        with self.assertRaises(studio.CameraError):
            st.act_bulb_start({})                                   # Bulb-Knopf gesperrt während der Serie
        st.act_series_stop({})
        self.assertTrue(wait_for(lambda: not st.series_active(), 15))
        self.assertEqual(st.series["done"], 1)

    def test_11_serie_raw_und_jpeg(self):
        self.cam.args.raw = True
        try:
            s = self.run_series(type="light", target="Orion", count=1, exposure=1, pause=0, download=True)
        finally:
            self.cam.args.raw = False
        files = sorted(os.listdir(s["folder"]))
        self.assertEqual([os.path.splitext(f)[1] for f in files], [".CR2", ".JPG"])
        self.assertEqual(os.path.splitext(files[0])[0], os.path.splitext(files[1])[0])   # gleicher Name

    # ---------- Live-Stack und Bibliothek (laufen zuletzt: „9a“ > „9_“)
    def wait_master(self, timeout=60):
        self.assertTrue(wait_for(lambda: self.st.master_job and not self.st.master_job["active"], timeout),
                        "\n".join(self.logs[-12:]))
        job = self.st.master_job
        self.assertIsNone(job["error"], "\n".join(self.logs[-12:]))
        return job["results"]

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9a_darks_mit_master_dann_live_stack(self):
        st, cam = self.st, self.cam
        cam.args.raw, cam.args.sky_speed, cam.focus = True, 120.0, 0
        st.act_set({"prop": "iso", "value": 0x70})
        st.act_set({"prop": "aperture", "value": 0x10})             # f/1.4: genug Sterne in 1 s
        try:
            cam.cap, cam.ambient = True, 22.0                         # Darks: Deckel drauf, warm
            s = self.run_series(type="dark", target="Stack", count=3, exposure=1, pause=0, master=True)
            self.assertEqual((s["download"], s["master"]), ("raw", True))
            dark = self.wait_master()[0]
            self.assertEqual((dark["kind"], dark["iso"], dark["n"], dark["exposure"]), ("dark", 3200, 3, 1.0))
            self.assertAlmostEqual(dark["temp"], 22, delta=1)
            self.assertEqual(len([f for f in os.listdir(s["folder"]) if f.endswith(".CR2")]), 3)

            cam.cap, cam.ambient = False, 16.0                         # Lights: Deckel ab, kälter
            st.act_live_start({"target": "Stack"})
            with self.assertRaises(studio.CameraError):
                st.act_live_start({})                                   # läuft schon
            self.run_series(type="light", target="Stack", count=3, exposure=1, pause=0, download="raw")
            live = st.live
            self.assertTrue(wait_for(lambda: live.status()["frames"] + live.status()["rejected"] >= 3
                                     and not live.status()["busy"], 30))
            info = live.status()
            self.assertEqual((info["frames"], info["kind"]), (3, "raw"), info["history"])
            self.assertEqual(info["calib"]["dark"], dark["name"])      # automatisch gewählt
            self.assertTrue(all("k" in h for h in info["history"]))
            self.assertEqual(st.last_light["iso"], 3200)
            st.act_live_analyze({})                                     # „Bild prüfen“
            self.assertTrue(wait_for(lambda: live.status()["analysis"] is not None, 20))
            self.assertTrue(any(i["topic"] == "Dark" for i in live.status()["analysis"]["items"]))
            st.act_live_stop({})
            self.assertTrue(wait_for(lambda: live.status()["done"], 20))
            self.assertTrue(live.saved and os.path.isfile(live.saved[0]))
            self.assertTrue(os.path.isfile(live.saved[0][:-4] + ".fits"))
        finally:
            cam.args.raw, cam.args.sky_speed, cam.cap, cam.ambient = False, 1.0, False, 10.0

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9b_bias_master_und_master_aus_ordner(self):
        st, cam = self.st, self.cam
        cam.set_mode("M")
        self.assertTrue(wait_for(lambda: not st.is_bulb_mode() and st.avail.get(studio.P_SHUTTER), 5))
        cam.args.raw, cam.cap = True, True
        try:
            s = self.run_series(type="bias", target="Stack", count=3, pause=0, master=True)
            bias = self.wait_master()[0]
            self.assertEqual((bias["kind"], bias["iso"], bias["n"]), ("bias", 3200, 3))
            self.assertTrue(bias["name"].startswith("MASTER-BIAS_ISO3200_"))
            # Kamera steht jetzt auf 1/4000 – Master-Darks damit wären nur Bias
            with self.assertRaisesRegex(studio.CameraError, "Bias"):
                st.act_series_start({"type": "dark", "target": "Stack", "count": 3, "master": True})
            self.assertFalse(st.series["active"])
            # Master der Darks weg (z. B. RAWs von Hand von der Karte kopiert): von den Rohbildern neu bauen
            session = os.path.basename(s["session"])
            info = st.library_info()
            old = next(x for x in info["sets"] if x["kind"] == "dark" and x["session"] == session)
            self.assertEqual((old["raw"], old["stale"]), (3, False))
            self.assertTrue(any(src["dark"] >= 3 for src in info["sources"]))
            st.library.delete(old["master"])
            new = next(x for x in st.library_info()["sets"] if x["id"] == old["id"])
            self.assertEqual((new["master"], new["stale"]), (None, True))
            self.assertEqual(st.act_calib_build({"id": old["id"]}), {"count": 1})
            dark = self.wait_master()[0]
            self.assertEqual((dark["kind"], dark["n"], dark["id"]), ("dark", 3, old["master"]))
            with self.assertRaisesRegex(studio.CameraError, "aktuell"):
                st.act_calib_build({"id": old["id"]})
        finally:
            cam.args.raw, cam.cap = False, False
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9c_flats_und_dark_flats_dann_live_stack_mit_flat(self):
        st, cam = self.st, self.cam
        cam.args.raw, cam.args.sky_speed, cam.focus = True, 60.0, 0
        st.act_set({"prop": "aperture", "value": 0x10})              # f/1.4 – Flats und Lights gleich
        st.act_set({"prop": "iso", "value": 0x58})                   # ISO 400 für die Flats
        try:
            # Flats: Moduswahlrad Av, Leuchtfläche vor dem Objektiv
            cam.set_mode("AV")
            self.assertTrue(wait_for(lambda: st.props.get(studio.P_AEMODE) == 2, 5))
            cam.panel = True
            s = self.run_series(type="flat", target="Flats", count=3, pause=0, master=True)
            flat = self.wait_master()[0]
            session = os.path.basename(s["session"])
            self.assertEqual((flat["kind"], flat["fnumber"], flat["focal"], flat["source"]),
                             ("flat", 1.4, 24.0, session))
            self.assertAlmostEqual(st.series["flat_level"], sim.AV_TARGET, delta=0.06)   # Rückmeldung beim Aufnehmen
            self.assertTrue(any("Flat-Helligkeit" in line for line in self.logs))
            self.assertEqual(st.last_flat["iso"], 400)
            # Dark-Flats: Moduswahlrad M, Deckel drauf – ISO und Zeit absichtlich falsch, das Studio stellt sie ein
            cam.panel, cam.cap = False, True
            cam.set_mode("M")
            self.assertTrue(wait_for(lambda: st.props.get(studio.P_AEMODE) == 3, 5))
            st.act_set({"prop": "iso", "value": 0x70})
            st.act_set({"prop": "shutter", "value": 0x6D})
            self.run_series(type="darkflat", target="Flats", count=3, pause=0, master=True)
            self.assertEqual(st.props[studio.P_ISO], 0x58, "\n".join(self.logs[-25:]))
            results = self.wait_master()
            self.assertEqual([r["kind"] for r in results], ["darkflat", "flat"])  # Flat neu – jetzt mit Dark-Flat
            df, flat2 = results
            self.assertEqual(df["iso"], 400)
            self.assertLess(abs(df["exposure"] / st.last_flat["exposure"] - 1), 0.25)
            self.assertEqual(flat2["flatcal"], df["name"])
            flats = [e for e in st.library.list() if e["kind"] == "flat" and e["source"] == session]
            self.assertEqual([e["name"] for e in flats], [flat2["name"]])          # alter Master-Flat ersetzt
            # Lights mit derselben Optik: der Live-Stack bietet die Flats an und stapelt nach dem Ja alles damit neu
            cam.cap = False
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))
            st.act_set({"prop": "iso", "value": 0x70})
            st.act_live_start({"target": "Flats"})
            self.run_series(type="light", target="Flats", count=2, exposure=1, pause=0, download="raw")
            live = st.live
            self.assertTrue(wait_for(lambda: live.status()["frames"] + live.status()["rejected"] >= 2
                                     and not live.status()["busy"], 30))
            self.assertTrue(wait_for(lambda: live.status()["offers"], 20), live.status())
            offer = live.status()["offers"][0]
            self.assertEqual((offer["session"], offer["master"], offer["fits"], live.status()["calib"]["flat"]),
                             (session, flat2["id"], True, None))
            self.assertIn(offer["id"], st.library_info()["match"])                  # ✓ in der Bibliothek
            with self.assertRaisesRegex(studio.CameraError, "nicht gefunden"):
                st.act_live_use({"kind": "flat", "choice": "gibt/es/nicht"})
            with self.assertRaisesRegex(studio.CameraError, "nicht gefunden"):      # ein Flat ist kein Dark
                st.act_live_use({"kind": "dark", "choice": offer["id"]})
            self.assertEqual(st.act_live_use({"kind": "flat", "choice": offer["id"]}), {"count": 2})
            self.assertTrue(wait_for(lambda: live.status()["frames"] + live.status()["rejected"] >= 2
                                     and not live.status()["busy"], 30))
            self.assertEqual(live.status()["calib"]["flat"], flat2["name"])
            self.assertTrue(any("2 Lights werden neu gestapelt" in x for x in self.logs))
            st.act_live_stop({})
            self.assertTrue(wait_for(lambda: live.status()["done"], 20))
            titles = [i["title"] for i in live.status()["analysis"]["items"]]
            self.assertTrue(any(t.startswith("Flat gleicht die Vignettierung aus") for t in titles), titles)
        finally:
            cam.args.raw, cam.args.sky_speed, cam.cap, cam.panel = False, 1.0, False, False
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9d_bildverwaltung_ablauf_mit_siril(self):
        """Ablagen, Prüfen, Stapeln, Fertig entwickeln – Siril hier als Ersatzprogramm, das die Schrittmarken
        ausgibt, Zwischenbilder anlegt und Ergebnisse schreibt (das echte Siril: tests mit siril-cli separat)."""
        st = self.st
        info = st.gallery_info()
        self.assertEqual(info["roots"][0]["key"], "studio")          # die eigene Ablage zuerst
        sessions = {x["name"]: x for x in info["roots"][0]["index"]["sessions"]}
        name = next(n for n in sessions if n.endswith("_Flats"))        # aus test_9c: Lights, Flats, Dark-Flats
        res = st.act_gallery_export({"session": name, "reveal": False})["export"]
        self.assertEqual(res["counts"]["light"], 2)
        sm = st.gallery_session("studio", name)
        self.assertEqual((sm["lights"], sm["calib"]["flat"]["n"]), (2, 3))
        with self.assertRaises(studio.CameraError):
            st._root("gibt-es-nicht")

        def wait_job():
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 60), st.gallery_job)
            self.assertIsNone(st.gallery_job["error"], st.gallery_job)
            return st.gallery_job

        st.act_gallery_check({"session": name})                        # echte Prüfung (numpy, rawpy)
        job = wait_job()
        self.assertEqual((job["check"]["n"], job["check"]["main"]), (2, 2))
        self.assertEqual(st.gallery_session("studio", name)["check"]["main"], 2)
        view = st.gallery_selection("studio", name)                     # Auslese: eins aussortieren, zurücklegen
        one = view["frames"][0]["name"]
        self.assertEqual(st.act_gallery_select({"session": name, "reject": [one]}), {"out": 1, "back": 0, "kept": 1})
        self.assertEqual([f["here"] for f in st.gallery_selection("studio", name)["frames"]], [False, True])
        self.assertEqual(st.act_gallery_select({"session": name, "reject": []}), {"out": 0, "back": 1, "kept": 2})
        for bad in ({"reject": None}, {"reject": ["x"]}, {"reject": [f["name"] for f in view["frames"]]}):
            with self.assertRaises(studio.CameraError):
                st.act_gallery_select(dict({"session": name}, **bad))

        fake = os.path.join(tempfile.mkdtemp(), "siril-cli")
        with open(fake, "w") as f:
            f.write("#!%s\n" % sys.executable + "\n".join([
                "import os, sys",
                "a = sys.argv; d = a[a.index('-d') + 1]",
                "for line in open(a[a.index('-s') + 1]):",
                "    line = line.strip()",
                "    if line.startswith('# >> '):",
                "        print('log: ' + line); print('progress: Konvertiere, 50.00%', flush=True)",
                "    elif line.startswith('save ../ergebnis_'):",
                "        os.makedirs(os.path.join(d, 'process'), exist_ok=True)",
                "        open(os.path.join(d, 'process', 'pp_light_00001.fit'), 'wb').write(b'x' * 5000)",
                "        open(os.path.join(d, 'ergebnis_2s.fit'), 'wb').write(b'x')",
                "    elif line.split()[:1] in (['savejpg'], ['savetif']):",
                "        ext = '.jpg' if line.startswith('savejpg') else '.tif'",
                "        open(os.path.join(d, line.split()[1] + ext), 'wb').write(b'x')",
                "print('log: Script-Ausführung erfolgreich.')", ""]))
        os.chmod(fake, 0o755)
        real = studio.gallery.siril_cli
        studio.gallery.siril_cli = lambda found=None: fake
        try:
            st.act_gallery_stack({"session": name})
            job = wait_job()
            self.assertGreater(len(job["steps"]), 5)
            self.assertEqual(job["index"], len(job["steps"]))          # jeder Schritt erkannt
            self.assertTrue(job["result"].endswith("siril/ergebnis_2s.fit"))
            folder = os.path.dirname(os.path.join(studio.OUT, job["result"]))
            self.assertEqual(job["freed"], 5000)                       # Zwischenbilder gelöscht
            self.assertFalse(os.path.isdir(os.path.join(folder, "process")))
            # Fertig entwickeln eines Live-Stacks (RGB-FITS)
            live = os.path.join(studio.OUT, "Astro", name, "livestack")
            os.makedirs(live, exist_ok=True)
            fits = os.path.join(live, "LIVESTACK_20261119-0100_3x2s_raw.fits")
            studio.imaging.write_fits(fits, studio.imaging.np.ones((20, 30, 3), studio.imaging.np.float32), [])
            rel = studio.gallery.rel_of(studio.OUT, fits)
            st.act_gallery_finish({"rel": rel})
            job = wait_job()
            stem = "LIVESTACK_20261119-0100_3x2s_raw_fertig"
            self.assertEqual(sorted(os.path.basename(r) for r in job["results"]), [stem + ".jpg", stem + ".tif"])
            self.assertFalse(os.path.exists(os.path.join(live, ".6d-fertig.ssf")))
            results = {r["name"]: r for r in st.gallery_session("studio", name)["results"]}
            self.assertTrue(results["LIVESTACK_20261119-0100_3x2s_raw"]["finished_jpg"].endswith("_fertig.jpg"))
            items = studio.gallery.items(studio.OUT, "r:", "all")          # Gruppe „Ergebnisse“
            self.assertIn("ergebnis_2s", [i["name"] for i in items])
            with self.assertRaises(studio.CameraError):                # Masters sind keine Ergebnisse
                st.act_gallery_finish({"rel": "Astro/Bibliothek/flats/x.fits"})
            with open(fake, "w") as f:                                  # Fehler von Siril kommt an
                f.write("#!/bin/sh\necho 'log: Fehler: keine Bilder'\nexit 1\n")
            st.act_gallery_stack({"session": name})
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 30))
            self.assertIn("keine Bilder", st.gallery_job["error"])
        finally:
            studio.gallery.siril_cli = real

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9e_bildverwaltung_mit_pixinsight(self):
        """Stapeln mit WBPP und Fertig entwickeln mit PixInsight – PixInsight als Ersatzprogramm, das die
        Ereigniszeilen der Skripte aus studio/pixinsight/ ausgibt und Dateien wie WBPP 3.1 hinterlässt (das echte
        PixInsight: von Hand, siehe docs/handbuch.md)."""
        st = self.st
        sessions = [x["name"] for x in st.gallery_info()["roots"][0]["index"]["sessions"]]
        name = next(n for n in sessions if n.endswith("_Flats"))        # aus test_9c: 2 Lights, Flats, Dark-Flats
        exe = fake_pixinsight.make(tempfile.mkdtemp())

        def wait_job():
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 60), st.gallery_job)
            return st.gallery_job

        real = studio.gallery.pixinsight_cli
        studio.gallery.pixinsight_cli = lambda found=None: exe
        try:
            info = st.gallery_info()
            self.assertEqual((info["pixinsight"], info["wbpp"]), (True, True))
            st.act_gallery_stack({"session": name, "tool": "pixinsight"})
            job = wait_job()
            self.assertIsNone(job["error"], job)
            self.assertEqual((job["tool"], len(job["steps"]), job["index"]), ("pixinsight", 4, 3))
            self.assertTrue(job["result"].endswith("/pixinsight/wbpp_2x2s.xisf"), job["result"])
            self.assertEqual(job["freed"], 5000)                        # Zwischenbilder gelöscht
            self.assertEqual(job["warnings"], ["Astrometrie: 1 failed"])
            dest = os.path.join(studio.OUT, "Astro", name, "pixinsight")
            self.assertEqual(sorted(os.listdir(os.path.join(dest, "wbpp"))), ["master"])
            sm = st.gallery_session("studio", name)
            self.assertEqual(sm["results"][0]["name"], "wbpp_2x2s")      # neuestes Ergebnis zuerst
            st.act_gallery_finish({"rel": job["result"], "tool": "pixinsight"})
            job = wait_job()
            self.assertIsNone(job["error"], job)
            self.assertEqual((job["label"], job["index"], job["steps"][-1]), ("Mit PixInsight entwickeln", 4,
                                                                              "Speichern"))
            self.assertNotIn(studio.gallery.PI_DENOISE_STEP, job["steps"])     # kein Modell auf diesem „Mac“
            self.assertEqual(sorted(os.path.basename(r) for r in job["results"]),
                             ["wbpp_2x2s_fertig-pi.jpg", "wbpp_2x2s_fertig-pi.tif"])
            r = next(x for x in st.gallery_session("studio", name)["results"] if x["name"] == "wbpp_2x2s")
            self.assertEqual(r["finished_by"], ["pixinsight"])
            bad = os.path.join(dest, "kaputt.xisf")                      # Fehler im Skript kommt an
            shutil.copy(os.path.join(dest, "wbpp_2x2s.xisf"), bad)
            st.act_gallery_finish({"rel": studio.gallery.rel_of(studio.OUT, bad), "tool": "pixinsight"})
            self.assertEqual(wait_job()["error"], "PixInsight: Bild kaputt")
            with self.assertRaises(studio.CameraError):
                st.act_gallery_finish({"rel": job["result"], "tool": "photoshop"})
        finally:
            studio.gallery.pixinsight_cli = real
        studio.gallery.pixinsight_cli = lambda found=None: None          # nicht installiert
        try:
            with self.assertRaisesRegex(studio.CameraError, "PixInsight ist nicht installiert"):
                st.act_gallery_stack({"session": name, "tool": "pixinsight"})
        finally:
            studio.gallery.pixinsight_cli = real

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9f_bildverwaltung_mit_rechner(self):
        """Stapeln und Fertig entwickeln auf dem Rechner (6D Rechner im selben Prozess, PixInsight als Ersatz),
        dazu das Vorab-Hochladen neuer Rohbilder während der Serie."""
        st = self.st
        dienst = load("rechner_dienst", "rechner/6d-rechner.py")
        dienst.log = lambda text: None
        worker = dienst.Worker(tempfile.mkdtemp(), fake_pixinsight.make(tempfile.mkdtemp()), name="pc-test", prefix=[])
        httpd = dienst.serve(worker, "geheim", "127.0.0.1", 0)
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        url = "http://127.0.0.1:%d" % httpd.server_address[1]
        sessions = [x["name"] for x in st.gallery_info()["roots"][0]["index"]["sessions"]]
        name = next(n for n in sessions if n.endswith("_Flats"))        # aus test_9c: 2 Lights, Flats, Dark-Flats
        rs = "Fotos_" + name                                            # Ablage des Tests heißt „Fotos“

        def wait_job():
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 60), st.gallery_job)
            self.assertIsNone(st.gallery_job["error"], st.gallery_job)
            return st.gallery_job

        self.assertFalse(st.gallery_info()["rechner"]["configured"])
        with self.assertRaisesRegex(studio.CameraError, "Rechner nicht eingerichtet"):
            st.act_gallery_stack({"session": name, "tool": "rechner"})
        info = st.act_rechner_config({"url": url, "token": "falsch"})["rechner"]
        self.assertEqual((info["configured"], info["ok"]), (True, False))
        self.assertIn("Schlüssel", info["error"])
        info = st.act_rechner_config({"url": url, "token": "geheim"})["rechner"]
        self.assertEqual((info["ok"], info["name"], info["wbpp"]), (True, "pc-test", True))
        info = st.act_rechner_config({"url": url, "live": True})["rechner"]       # leerer Schlüssel: bleibt
        self.assertEqual((info["ok"], info["live"], info["token_set"]), (True, True, True))
        self.assertNotIn("token", info)                                 # der Schlüssel geht nicht an die Oberfläche
        with self.assertRaises(studio.CameraError):
            st.act_rechner_config({"url": "http://a b"})

        st.act_gallery_stack({"session": name, "tool": "rechner"})
        job = wait_job()
        self.assertEqual((job["tool"], job["freed"], job["warnings"]), ("rechner", 5000, ["Astrometrie: 1 failed"]))
        self.assertTrue(job["result"].endswith("/pixinsight/wbpp_2x2s.xisf"), job["result"])
        local = os.path.join(studio.OUT, job["result"])
        self.assertTrue(os.path.isfile(local))
        remote = worker.listing(rs)
        self.assertEqual(len([r for r in remote if r.startswith("Rohbilder/Light/")]), 2)
        self.assertEqual(len([r for r in remote if r.startswith("Rohbilder/Flat/")]), 3)
        st.act_gallery_finish({"rel": job["result"], "tool": "rechner"})
        job = wait_job()
        self.assertEqual(job["label"], "Auf dem Rechner entwickeln")
        for r in job["results"]:
            self.assertTrue(os.path.isfile(os.path.join(studio.OUT, r)), r)
        self.assertEqual(sorted(os.path.basename(r) for r in job["results"]),
                         ["wbpp_2x2s_fertig-pi.jpg", "wbpp_2x2s_fertig-pi.tif"])
        there = os.path.join(worker.sessions, rs, "wbpp_2x2s.xisf")
        self.assertAlmostEqual(os.path.getmtime(local), os.path.getmtime(there), places=1)     # gilt als dieselbe
        # auf dem Mac geändert, gleich groß: der Rechner muss die neue Fassung entwickeln
        with open(local, "r+b") as f:
            f.seek(-1000, os.SEEK_END)
            f.write(b"\x07" * 500)
        os.utime(local, (time.time() + 5,) * 2)
        st.act_gallery_finish({"rel": studio.gallery.rel_of(studio.OUT, local), "tool": "rechner"})
        wait_job()
        with open(local, "rb") as a, open(there, "rb") as b:
            self.assertEqual(a.read(), b.read())
        # auf dem Rechner von Hand bearbeitet: nicht überschreiben
        os.utime(there, (time.time() + 600,) * 2)
        st.act_gallery_finish({"rel": studio.gallery.rel_of(studio.OUT, local), "tool": "rechner"})
        self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 60))
        self.assertIn("neuere Fassung von wbpp_2x2s.xisf", st.gallery_job["error"])

        # während einer Serie: ein neues Light geht von selbst hoch (der Durchlauf, den der Hintergrund alle 20 s macht)
        lights = os.path.join(studio.OUT, "Astro", name, "lights")
        first = sorted(n for n in os.listdir(lights) if n.endswith(".CR2"))[0]
        extra = os.path.join(lights, first.replace("_0001", "_0099"))
        shutil.copy(os.path.join(lights, first), extra)
        iso = studio.gallery.meta_of(extra)["iso"]          # Bias mit anderer ISO: der Export nähme ihn nicht
        odd = os.path.join(studio.OUT, "Astro", name, "biases", "BIAS_x_ISO%d_0001.CR2" % (iso * 2))
        os.makedirs(os.path.dirname(odd), exist_ok=True)
        with open(odd, "wb") as f:
            f.write(sim.dng_bytes(sim.Sensor().frame(0.001, iso * 2, 20.0),
                                  {"exposure": 1 / 4000, "iso": iso * 2, "temp": 20.0, "time": "2026:11:18 23:00:00"}))
        old = time.time() - 60
        for p in (extra, odd):
            os.utime(p, (old, old))
        try:
            state = st.rechner_live_pass()
            self.assertIsNone(state["error"])
            remote = worker.listing(rs)
            self.assertIn("Rohbilder/Light/" + studio.gallery.wbpp_name(extra, "light"), remote)
            self.assertNotIn("Rohbilder/Bias/" + studio.gallery.wbpp_name(odd, "bias"), remote)
            self.assertEqual(st.snapshot()["rechner_live"]["session"], state["session"])
        finally:
            for p in (extra, odd):
                os.remove(p)
            if not os.listdir(os.path.dirname(odd)):
                os.rmdir(os.path.dirname(odd))
            st.act_rechner_config({"url": ""})                          # Rechner wieder aus
        self.assertFalse(st.gallery_info()["rechner"]["configured"])

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9f2_baender_und_gradient_entfernen(self):
        """Ansicht, Vorschau und Auftrag für „Bänder/Gradient …“: neuer Stapel daneben, Einstellungen gemerkt."""
        st, np = self.st, studio.imaging.np
        session = "2026-11-20_Schleier"
        base = os.path.join(studio.OUT, "Astro", session)
        self.addCleanup(shutil.rmtree, base, True)
        os.makedirs(os.path.join(base, "siril"))
        rng = np.random.default_rng(5)
        y, x = np.mgrid[0:400, 0:600]
        img = (100 + 0.05 * x + 6 * np.sin((x + y) / 40))[..., None] + rng.normal(0, 3, (400, 600, 3))
        path = os.path.join(base, "siril", "ergebnis_30s.fit")
        studio.imaging.write_fits(path, img, [("FOCALLEN", 135.0, None), ("EXPTIME", 30.0, None)])
        rel = studio.gallery.rel_of(studio.OUT, path)

        view = st.gallery_sky("studio", rel)
        self.assertEqual((view["mode"], view["saved"], view["wide"], view["dest"], view["exists"]),
                         ("fein", False, False, "ergebnis_30s_ohne-gradient.fit", None))
        self.assertTrue(base64.b64decode(view["png"]).startswith(b"\x89PNG"))
        region = {"x": 0.5, "y": 0.5, "rx": 0.1, "ry": 0.1}
        body = {"root": "studio", "rel": rel, "regions": [region], "mode": "breit", "pattern": False}
        png = base64.b64decode(st.act_gallery_sky_preview(body)["png"])
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertNotEqual(png, base64.b64decode(view["png"]))
        for bad in ({"mode": "x"}, {"regions": [{"x": 1}]}, {"rel": rel + "x"},
                    {"regions": [dict(region, rx=1, ry=1)]}):
            with self.assertRaises(studio.CameraError):
                st.act_gallery_sky_preview(dict(body, **bad))
        with open(path, "rb") as f:
            before = f.read()
        started = st.act_gallery_sky(body)["started"]
        self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 60), st.gallery_job)
        job = st.gallery_job
        self.assertEqual((job["error"], job["kind"], job["started"], len(job["steps"])), (None, "sky", started, 4))
        self.assertLess(job["sky"]["after"], job["sky"]["before"])
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)                          # das Original bleibt
        res = {r["name"]: r for r in st.gallery_session("studio", session)["results"]}
        self.assertEqual({n: (r["flattened"], r["outdated"]) for n, r in res.items()},
                         {"ergebnis_30s": (False, False), "ergebnis_30s_ohne-gradient": (True, False)})
        view = st.gallery_sky("studio", rel)
        self.assertEqual((view["saved"], view["mode"], view["pattern"], view["regions"]),
                         (True, "breit", False, [region]))
        self.assertTrue(view["exists"])
        with self.assertRaisesRegex(studio.CameraError, "schon entfernt"):
            st.act_gallery_sky(dict(body, rel=job["result"]))
        os.utime(path, (time.time() + 60,) * 2)                         # neu gestapelt: die bearbeitete ist überholt
        res = {r["name"]: r for r in st.gallery_session("studio", session)["results"]}
        self.assertTrue(res["ergebnis_30s_ohne-gradient"]["outdated"])

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9g_kalibrierbilder_von_der_karte_nachladen(self):
        """Darks blieben auf der Karte: Warnung, dann nachladen – trotz falscher Kamera-Uhr, Zählersprung nach
        IMG_9999 und eines alten Bilds gleichen Namens."""
        st, cam = self.st, self.cam
        cam.args.raw, cam.clock_offset, number = True, -3574, cam.next_img
        cam.next_img = 9998
        old = 0x8001                                                   # voriges Jahr: auch ein IMG_0001.CR2
        cam.objects[old] = ("IMG_0001.CR2", b"alt", "20251118T223000.0")
        try:
            self.run_series(type="light", target="Karte", count=1, exposure=1, pause=0, download="raw")
            s = self.run_series(type="dark", target="Karte", count=4, exposure=1, pause=0, download="none")
            name = os.path.basename(s["session"])
            rows = [r for r in self.csv_rows(s) if r["typ"] == "Dark" and r["datei"].endswith(".CR2")]
            self.assertEqual([r["kameradatei"] for r in rows], ["IMG_9999.CR2"] + ["IMG_000%d.CR2" % i
                                                                                   for i in (1, 2, 3)])
            self.assertEqual(st.gallery_session("studio", name)["on_card"], {"dark": 4})

            card = dict(cam.objects)
            gone = next(h for h, o in cam.objects.items() if o[0] == "IMG_0003.CR2")     # an der Kamera gelöscht
            lost = cam.objects.pop(gone)
            st.act_gallery_fetch({"session": name})
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 30), st.gallery_job)
            job = st.gallery_job
            self.assertEqual((job["error"], job["loaded"], job["kind"]), (None, 3, "fetch"))
            self.assertIn("1 von 4 Bildern sind nicht auf der Karte", job["warnings"][0])
            for r in rows[:3]:
                with open(os.path.join(s["folder"], r["datei"]), "rb") as f:
                    data = f.read()
                self.assertIn(data, [o[1] for h, o in card.items() if h != old and o[0] == r["kameradatei"]])
            self.assertEqual([r["geladen"] for r in self.csv_rows(s) if r["datei"].endswith(".CR2")],
                             ["ja", "ja", "ja", "ja", studio.astro.NOT_FOUND])
            sm = st.gallery_session("studio", name)
            self.assertEqual((sm["on_card"], sm["not_found"], sm["calib"]["dark"]["n"]), ({}, {"dark": 1}, 3))
            if studio.imaging.missing() is None:                       # auch dafür entsteht der Master von selbst
                self.assertEqual(self.wait_master()[0]["n"], 3)

            st.act_gallery_fetch({"session": name})                    # fehlt weiterhin: klare Meldung
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 30))
            self.assertIn("andere Karte eingelegt oder gelöscht", st.gallery_job["error"])
            cam.objects[gone] = lost                                   # richtige Karte wieder drin
            st.act_gallery_fetch({"session": name})
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 30))
            self.assertIsNone(st.gallery_job["error"])
            self.assertEqual(cam.objects, card)                        # auf der Karte bleibt alles, wie es war
            with self.assertRaisesRegex(studio.CameraError, "nichts mehr"):
                st.act_gallery_fetch({"session": name})
        finally:
            cam.args.raw, cam.clock_offset, cam.next_img = False, 0, number
            cam.objects.pop(old, None)

    def test_9i_nachladen_wartet_und_behaelt_geladenes(self):
        st, cam = self.st, self.cam
        cam.args.raw = True
        try:
            s = self.run_series(type="dark", target="Abbruch", count=2, exposure=1,
                                pause=0, download="none")
        finally:
            cam.args.raw = False
        name, real, calls = os.path.basename(s["session"]), st.fetch_object, []

        def fetch(handle, size, filename, progress=None):
            calls.append(filename)
            if len(calls) == 2:
                raise studio.CameraError("Kamera nicht verbunden")
            return real(handle, size, filename, progress)
        st.fetch_object = fetch
        try:
            st.downloading = {"name": "LIGHT_neu.CR2", "total": 1, "got": 0}       # eine neue Aufnahme lädt gerade
            st.act_gallery_fetch({"session": name})
            self.assertTrue(wait_for(lambda: "wartet" in st.gallery_job["detail"], 20), st.gallery_job)
            self.assertEqual(calls, [])
            st.downloading = None
            self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 20))
        finally:
            st.fetch_object, st.downloading = real, None
        self.assertIn("1 von 2 Bildern geladen", st.gallery_job["error"])
        self.assertEqual(st.gallery_session("studio", name)["on_card"], {s["type"]: 1})
        st.act_gallery_fetch({"session": name})                                    # nochmal holt den Rest
        self.assertTrue(wait_for(lambda: not st.gallery_job["active"], 20))
        self.assertEqual((st.gallery_job["error"], st.gallery_job["loaded"]), (None, 1))

    def test_9h_nachladen_wird_abgelehnt(self):
        st = self.st
        s = self.run_series(type="dark", target="Ablehnen", count=1, exposure=1, pause=0, download="none")
        name = os.path.basename(s["session"])
        with self.assertRaisesRegex(studio.CameraError, "nichts mehr"):    # nur JPEG: hilft beim Stapeln nicht
            st.act_gallery_fetch({"session": name})
        with self.assertRaises(studio.CameraError):
            st.act_gallery_fetch({"session": "../x"})
        row = dict(self.csv_rows(s)[0], datei="DARK_x_0009.CR2", kameradatei="IMG_0009.CR2")
        studio.astro.log_file(s["session"], row)
        roots, other = st.gallery_roots, tempfile.mkdtemp()
        st.gallery_roots = lambda: roots() + [{"key": "kamera", "label": "Kamera", "path": other}]
        try:
            with self.assertRaisesRegex(studio.CameraError, "anderen Ablage"):
                st.act_gallery_fetch({"root": "kamera", "session": name})
        finally:
            st.gallery_roots = roots
        shot = st.photos[0] if st.photos else None
        st.act_bulb_start({"seconds": 0})
        try:
            with self.assertRaisesRegex(studio.CameraError, "gerade eine Aufnahme"):
                st.act_gallery_fetch({"session": name})
        finally:
            st.act_bulb_stop({})                    # das Bild abwarten: sonst zählt es zur nächsten Serie
            self.assertTrue(wait_for(lambda: st.photos and st.photos[0] is not shot, 20))

    # ---------- Verwaltung der Kalibrierbilder
    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9j_darks_nach_bedarf_aufnehmen_und_verwalten(self):
        """Lights ohne passende Darks → Bedarf → Aufnahme mit deren ISO und Zeit → von selbst gewählt."""
        st, cam = self.st, self.cam
        cam.args.raw, cam.args.sky_speed, ambient, cam.ambient = True, 120.0, cam.ambient, 21.0
        self.use_iso("1600")
        try:
            s = self.run_series(type="light", target="Bedarf", count=3, exposure=2, pause=0, download="raw")
            name = os.path.basename(s["session"])
            sm = st.gallery_session("studio", name)
            d, need = sm["calib"]["dark"], sm["need"]
            self.assertEqual((d["fits"], d["set"], d["state"], need["needs_darks"], need["iso"], need["exposure"]),
                             (False, None, "warn", True, 1600, 2.0))
            self.assertIn("Keine passenden Darks für ISO 1600 · 2 s", d["text"])
            self.use_iso("3200")                                        # die Kamera steht inzwischen woanders

            cam.cap, cam.ambient, n = True, 5.0, len(self.logs)         # noch zu kalt: wird gemeldet
            s = self.run_series(type="dark", target="Darks", count=3, exposure=77, pause=0, need=need)
            self.assertEqual((s["exposure"], s["master"], s["download"], len(s["dark_temps"])), (2.0, True, "raw", 3))
            self.assertEqual(studio.fmt_iso(st.props[studio.P_ISO]), "1600")
            self.assertTrue(any("noch zu kalt" in x for x in self.logs[n:]))
            self.wait_master()
            d = st.gallery_session("studio", name)["calib"]["dark"]
            self.assertEqual((d["fits"], d["nearest"]["session"]), (False, os.path.basename(s["session"])))

            cam.ambient = 21.0                                           # jetzt warm genug: eigener Satz
            s = self.run_series(type="dark", target="Darks", count=3, pause=0, need=need)
            warm = self.wait_master()
            self.assertEqual([m["n"] for m in warm], [3])
            d, dn = st.gallery_session("studio", name)["calib"]["dark"], os.path.basename(s["session"])
            self.assertEqual((d["state"], d["set"]["session"], d["set"]["master"], d["n"], d["from"]),
                             ("ok", dn, warm[0]["id"], 3, dn))
            info = st.calib_info("studio")
            self.assertTrue(info["own"])
            mine = [x for x in info["sets"] if x["session"] == dn and x["iso"] == 1600]
            self.assertEqual([(x["n"], x["stale"]) for x in mine], [(3, False)] * 2)
            self.assertEqual([x["used_by"] for x in mine], [[], [name]])
            row = next(n for n in info["needs"] if n["session"] == name)
            self.assertEqual((row["calib"]["dark"]["set"]["id"], row["lights"]), (mine[1]["id"], 3))

            # der Satz wächst (2 Darks mehr, zu wenige für einen Master) → überholt → neu bauen ersetzt den alten
            before = len(st.library.list())
            self.run_series(type="dark", target="Darks", count=2, exposure=2, pause=0, download="raw")
            x = [x for x in st.calib_info("studio")["sets"] if x["id"] == mine[1]["id"]][0]
            self.assertEqual((x["n"], x["stale"]), (5, True))
            self.assertEqual(st.act_calib_build({"id": x["id"]}), {"count": 1})
            self.assertEqual(self.wait_master()[0]["n"], 5)
            x = [x for x in st.calib_info("studio")["sets"] if x["id"] == mine[1]["id"]][0]
            self.assertEqual((x["n"], x["stale"], len(st.library.list())), (5, False, before))

            # Toleranz: mit ±20 °C passt auch der kalte Satz, gewählt bleibt der nähere
            st.act_calib_tol({"tol": 20})
            self.assertEqual(st.library_info()["dark_tol"], 20)
            self.assertEqual(st.gallery_session("studio", name)["calib"]["dark"]["set"]["id"], x["id"])
            moved = st.act_calib_remove({"id": x["id"]})
            self.assertEqual(moved, {"moved": 5})
            d = st.gallery_session("studio", name)["calib"]["dark"]
            self.assertEqual((d["fits"], d["set"]["id"]), (True, mine[0]["id"]))
            self.assertIsNone(st.library.get(x["master"]))
            self.assertEqual(len(os.listdir(os.path.join(s["session"], "verworfen", "darks"))), 5)   # zurücklegbar
        finally:
            st.library.dark_tol = 5
            cam.args.raw, cam.args.sky_speed, cam.cap, cam.ambient = False, 1.0, False, ambient
            self.use_iso("3200")

    def use_iso(self, label):
        st = self.st
        code = next(c for c in st.avail[studio.P_ISO] if studio.fmt_iso(c) == label)
        st.act_set({"prop": "iso", "value": code})
        self.assertTrue(wait_for(lambda: st.props[studio.P_ISO] == code, 5))

    def test_9k_darks_nach_bedarf_abgelehnt(self):
        st, cam = self.st, self.cam
        start = {"type": "dark", "target": "Darks", "count": 3, "pause": 0}
        iso = st.props[studio.P_ISO]
        for need, msg in (({"iso": 800}, "unvollständig"), ({"iso": 800, "exposure": 0.01}, "brauchen keine Darks"),
                          ({"iso": 123, "exposure": 30}, "lässt sich an der Kamera gerade nicht")):
            with self.assertRaisesRegex(studio.CameraError, msg):
                st.act_series_start(dict(start, need=need))
        with self.assertRaisesRegex(studio.CameraError, "Moduswahlrad auf M"):       # Bias mit der ISO der Lights
            st.act_series_start(dict(start, type="bias", need={"iso": 800, "exposure": 60}))
        try:
            cam.set_mode("M")
            self.assertTrue(wait_for(lambda: not st.is_bulb_mode() and st.avail.get(studio.P_SHUTTER), 5))
            with self.assertRaisesRegex(studio.CameraError, "Moduswahlrad auf B"):
                st.act_series_start(dict(start, need={"iso": 800, "exposure": 60, "temp": 20}))
            cam.set_mode("Av")
            self.assertTrue(wait_for(lambda: st.props.get(studio.P_AEMODE) == 2, 5))
            with self.assertRaisesRegex(studio.CameraError, "B oder M"):
                st.act_series_start(dict(start, need={"iso": 800, "exposure": 2, "temp": 20}))
        finally:
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))
        self.assertEqual(st.props[studio.P_ISO], iso)                        # abgelehnt heißt: nichts verstellt
        self.assertFalse(st.series_active())
        for body in ({"tol": "warm"}, {"tol": 0}, {"tol": 50}):
            with self.assertRaises(studio.CameraError):
                st.act_calib_tol(body)
        with self.assertRaisesRegex(studio.CameraError, "nicht gefunden"):
            st.act_calib_remove({"id": "../x"})

    @unittest.skipUnless(studio.imaging.missing() is None, "braucht numpy und rawpy (venv)")
    def test_9l_darks_im_modus_m_stellt_iso_und_zeit(self):
        """Nach dem Bedarf einer Sitzung stellt das Studio für Darks ISO und Zeit ein, für Bias nur die ISO."""
        st, cam = self.st, self.cam
        cam.args.raw, cam.cap = True, True
        try:
            cam.set_mode("M")
            self.assertTrue(wait_for(lambda: not st.is_bulb_mode() and st.avail.get(studio.P_SHUTTER), 5))
            s = self.run_series(type="dark", target="DarksM", count=3, pause=0,
                                need={"iso": 400, "exposure": 1.3, "temp": None})
            e = self.wait_master()[0]
            self.assertEqual((s["done"], e["iso"], round(e["exposure"], 1)), (3, 400, 1.3))
            s = self.run_series(type="bias", target="Bias", count=3, pause=0, need={"iso": 800, "exposure": 30})
            e = self.wait_master()[0]
            self.assertEqual((e["kind"], e["iso"], cam.props[sim.P_SHUTTER]), ("bias", 800, max(sim.SHUTTER_CODES)))
        finally:
            cam.args.raw, cam.cap = False, False
            cam.set_mode("B")
            self.assertTrue(wait_for(lambda: st.is_bulb_mode(), 5))
            self.use_iso("3200")


if __name__ == "__main__":
    unittest.main()
