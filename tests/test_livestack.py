"""Tests für Live-Stack, Kalibrier-Bibliothek und Bilddaten – ohne Kamera.

Rechentests brauchen numpy (und für RAWs rawpy) aus der venv; ohne werden sie übersprungen.
Ausführen:  .venv/bin/python -m unittest tests.test_livestack -v
"""
import datetime
import importlib.util
import os
import shutil
import struct
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "studio"))
import calib  # noqa: E402
import imaging  # noqa: E402
import livestack  # noqa: E402
import saetze  # noqa: E402

_spec = importlib.util.spec_from_file_location("sim6d_ls", os.path.join(ROOT, "sim", "sim6d.py"))
sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim)

np = imaging.np
HAS_NUMPY = np is not None
HAS_RAWPY = imaging.rawpy is not None


def tiff_with_makernote(model, camera_info):
    """Minimale CR2-ähnliche TIFF-Datei: IFD0 (Modell) → EXIF (ISO, Zeit) → Canon-MakerNote (CameraInfo)."""
    def entry(tag, typ, count, value):
        return struct.pack("<HHII", tag, typ, count, value)
    model_b = model.encode() + b"\0"
    ifd0_at, exif_at, maker_at, data_at = 8, 64, 128, 192
    ifd0 = struct.pack("<H", 2) + entry(0x110, 2, len(model_b), data_at) + entry(0x8769, 4, 1, exif_at) + b"\0" * 4
    exif = (struct.pack("<H", 3) + entry(0x829A, 5, 1, data_at + 32) + entry(0x8827, 3, 1, 3200)
            + entry(0x927C, 7, 6 + 12 + 4, maker_at) + b"\0" * 4)
    maker = struct.pack("<H", 1) + entry(0x000D, 7, len(camera_info), data_at + 48) + b"\0" * 4
    data = model_b.ljust(32, b"\0") + struct.pack("<II", 30, 1).ljust(16, b"\0") + camera_info
    out = bytearray(b"II*\0" + struct.pack("<I", ifd0_at))
    for pos, block in ((ifd0_at, ifd0), (exif_at, exif), (maker_at, maker), (data_at, data)):
        out += b"\0" * (pos - len(out)) + block
    return bytes(out)


class TestMetadaten(unittest.TestCase):
    """Läuft auch ohne numpy."""

    def test_temperatur_der_6d(self):
        info = bytearray(64)
        info[0x1B] = 128 + 14                                       # 14 °C (Wert − 128)
        with tempfile.NamedTemporaryFile(suffix=".CR2", delete=False) as f:
            f.write(tiff_with_makernote("Canon EOS 6D", bytes(info)))
        self.addCleanup(os.remove, f.name)
        m = imaging.read_meta(f.name)
        self.assertEqual((m["model"], m["iso"], m["exposure"], m["temp"]), ("Canon EOS 6D", 3200, 30.0, 14.0))

    def test_andere_kamera_ohne_temperatur(self):
        info = bytearray(64)
        info[0x1B] = 128 + 14
        with tempfile.NamedTemporaryFile(suffix=".CR2", delete=False) as f:
            f.write(tiff_with_makernote("Canon EOS 5D", bytes(info)))
        self.addCleanup(os.remove, f.name)
        self.assertIsNone(imaging.read_meta(f.name)["temp"])         # Position nur für die 6D geprüft

    def test_simulator_raw_metadaten(self):
        px = sim.Sensor().frame(2, 1600, 12.5)
        data = sim.dng_bytes(px, {"exposure": 2, "iso": 1600, "temp": 12.5, "time": "2026:11:18 23:14:05",
                                  "fnumber": 2.8, "focal": 24.0, "lens": "Simulator 24mm"})
        with tempfile.NamedTemporaryFile(suffix=".CR2", delete=False) as f:
            f.write(data)
        self.addCleanup(os.remove, f.name)
        m = imaging.read_meta(f.name)
        self.assertEqual((m["iso"], m["exposure"], m["temp"], m["time"]), (1600, 2.0, 12.5, "2026-11-18 23:14:05"))
        self.assertEqual((m["fnumber"], m["focal"], m["lens"]), (2.8, 24.0, "Simulator 24mm"))

    def test_optik_vergleich(self):
        a = {"fnumber": 4.0, "focal": 24.0, "lens": "24mm"}
        self.assertEqual(calib.optics_mismatch(a, dict(a)), (False, 0))
        self.assertTrue(calib.optics_mismatch(a, dict(a, fnumber=2.8))[0])        # andere Blende
        self.assertTrue(calib.optics_mismatch(a, dict(a, focal=35.0))[0])
        self.assertEqual(calib.optics_mismatch(a, dict(a, fnumber=None)), (False, 1))   # manuelles Objektiv

    def test_fits_kopf_ohne_numpy(self):
        cards = "".join([imaging._card("SIMPLE", True), imaging._card("BITPIX", -32), imaging._card("NAXIS", 0),
                         imaging._card("EXPTIME", 30.0, "s"), imaging._card("INSTRUME", "Canon EOS 6D"),
                         imaging._card("CCD-TEMP", -3.5), "END".ljust(80)])
        with tempfile.NamedTemporaryFile(suffix=".fits", delete=False) as f:
            f.write(cards.ljust(2880).encode())
        self.addCleanup(os.remove, f.name)
        h, pos = imaging.read_fits_header(f.name)
        self.assertEqual(pos, 2880)
        self.assertEqual((h["EXPTIME"], h["INSTRUME"], h["CCD-TEMP"]), (30.0, "Canon EOS 6D", -3.5))
        self.assertIsInstance(h["EXPTIME"], float)


def star_field(h, w, stars, a=1 + 0j, t=0j, sigma=1.6, bg=300.0, noise=10.0, seed=0, H=None):
    """CFA-Bild mit Gauß-Sternen an a·z + t (z = Sternposition) – oder an H·z (3×3, projektiv)."""
    rng = np.random.default_rng(seed)
    img = np.full((h, w), bg, np.float32)
    yy, xx = np.mgrid[0:17, 0:17]
    for (x, y, f) in stars:
        if H is not None:
            z = complex(*livestack.project(H, np.array([[x, y]], float))[0])
        else:
            z = a * complex(x, y) + t
        x0, y0 = int(z.real) - 8, int(z.imag) - 8
        if 0 <= x0 < w - 17 and 0 <= y0 < h - 17:
            img[y0:y0 + 17, x0:x0 + 17] += f * np.exp(-((xx + x0 - z.real) ** 2 + (yy + y0 - z.imag) ** 2)
                                                      / (2 * sigma ** 2))
    return img + rng.normal(0, noise, img.shape).astype(np.float32)


@unittest.skipUnless(HAS_NUMPY, "braucht numpy (venv)")
class TestRechnung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(3)
        cls.h, cls.w = 900, 1400
        cls.stars = list(zip(rng.uniform(0, cls.w, 250), rng.uniform(0, cls.h, 250), rng.uniform(80, 3000, 250)))

    def test_dark_optimierung_findet_k(self):
        rng = np.random.default_rng(5)
        thermal = np.abs(rng.normal(0, 2, (self.h, self.w))).astype(np.float32)
        hot = rng.choice(thermal.size, 3000, replace=False)
        thermal.flat[hot] += rng.exponential(250, 3000).astype(np.float32)
        light = star_field(self.h, self.w, self.stars) + 0.63 * thermal
        self.assertAlmostEqual(livestack.optimize_k(light, thermal), 0.63, delta=0.02)

    def test_ausrichtung_mit_drehung(self):
        rgb_ref = star_field(self.h, self.w, self.stars, seed=1)
        a_true, t_true = np.exp(1j * np.radians(1.2)), 21.5 - 13.25j
        moved = star_field(self.h, self.w, self.stars, a_true, t_true, seed=2)
        ref, _ = livestack.find_stars(rgb_ref)
        new, fwhm = livestack.find_stars(moved)
        self.assertGreater(len(new), 40)
        self.assertAlmostEqual(fwhm, 2.355 * 1.6, delta=1.0)
        H, n, rms = livestack.register(new, ref)                       # neue Position → Referenz
        self.assertGreater(n, 30)
        self.assertLess(rms, 0.3)
        self.assertAlmostEqual(livestack.describe(H, (700, 450))[2], -1.2, delta=0.01)
        z = complex(700, 450)                                          # Probe: Punkt hin und zurück
        moved_z = a_true * z + t_true
        back = livestack.project(H, np.array([[moved_z.real, moved_z.imag]]))[0]
        self.assertLess(np.hypot(back[0] - z.real, back[1] - z.imag), 0.1)

    def test_weitwinkel_drehung_ist_projektiv(self):
        """Himmel dreht sich um die Kamera: ein 24-mm-Objektiv bildet das als Homographie K·R·K⁻¹ ab. Drehen und
        Verschieben allein lässt die Ränder daneben – genau die Doppelsterne der echten 6D."""
        f, c = 1100.0, (self.w / 2, self.h / 2)                       # ~24 mm bei halber Auflösung
        K = np.array([[f, 0, c[0]], [0, f, c[1]], [0, 0, 1]])
        ax = np.array([0.3, 0.8, 0.5]) / np.linalg.norm([0.3, 0.8, 0.5])     # Himmelspol schräg zur Blickrichtung
        th = np.radians(1.5)
        X = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + np.sin(th) * X + (1 - np.cos(th)) * X @ X
        H_true = K @ R @ np.linalg.inv(K)
        H_true /= H_true[2, 2]
        ref, _ = livestack.find_stars(star_field(self.h, self.w, self.stars, seed=1))
        new, _ = livestack.find_stars(star_field(self.h, self.w, self.stars, H=H_true, seed=2))
        H, n, rms = livestack.register(new, ref)
        self.assertGreater(n, 40)
        self.assertLess(rms, 0.3)
        corners = np.array([[40.0, 40.0], [self.w - 40, 40], [40, self.h - 40], [self.w - 40, self.h - 40]])
        err = np.hypot(*(livestack.project(H, livestack.project(H_true, corners)) - corners).T)
        self.assertLess(err.max(), 0.5)                                # Ecken treffen
        zs = livestack.project(H_true, corners)                        # zum Vergleich: beste Ähnlichkeit
        a, t = livestack.fit_similarity(zs[:, 0] + 1j * zs[:, 1], corners[:, 0] + 1j * corners[:, 1])
        sim_err = np.abs(a * (zs[:, 0] + 1j * zs[:, 1]) + t - (corners[:, 0] + 1j * corners[:, 1]))
        self.assertGreater(sim_err.max(), 2.0)

    def test_fremdes_sternfeld_wird_abgelehnt(self):
        rng = np.random.default_rng(9)
        other = list(zip(rng.uniform(0, self.w, 250), rng.uniform(0, self.h, 250), rng.uniform(80, 3000, 250)))
        ref, _ = livestack.find_stars(star_field(self.h, self.w, self.stars))
        new, _ = livestack.find_stars(star_field(self.h, self.w, other))
        self.assertIsNone(livestack.register(new, ref))

    def test_hotpixel_filter_laesst_sterne_stehen(self):
        img = star_field(self.h, self.w, self.stars, sigma=1.0, noise=5)
        before = img.copy()
        img[100, 100] += 2000
        img[300, 501] += 900
        livestack.hot_filter(img)
        self.assertLess(img[100, 100] - before[100, 100], 100)
        self.assertLess(img[300, 501] - before[300, 501], 100)
        x, y, _ = max(self.stars, key=lambda s: s[2] if 20 < s[0] < self.w - 20 and 20 < s[1] < self.h - 20 else 0)
        self.assertEqual(img[int(round(y)), int(round(x))], before[int(round(y)), int(round(x))])

    def test_verzerren_trifft_die_referenz(self):
        rgb = np.repeat(star_field(self.h, self.w, self.stars)[..., None], 3, axis=2)
        a, t = np.exp(1j * np.radians(0.5)), 4.25 + 2.5j
        out, valid = livestack.warp(rgb, livestack.similarity_matrix(a, t))
        self.assertGreater(valid.mean(), 0.97)
        back, _ = livestack.find_stars(out[..., 0] + (~valid) * 300)
        H = livestack.register(back, livestack.find_stars(rgb[..., 0])[0])[0]  # verzerrt → Original
        z = a * complex(700, 450) + t                                  # Stern bei (700, 450) liegt verzerrt bei a·z + t
        p = livestack.project(H, np.array([[z.real, z.imag]]))[0]
        self.assertLess(np.hypot(p[0] - 700, p[1] - 450), 0.2)

    def test_hintergrund_modell_findet_vignettierung_und_gradient(self):
        h, w = 400, 600
        y, x = np.mgrid[0:h, 0:w]
        half = np.hypot(w, h) / 2
        r2 = ((x - w / 2) ** 2 + (y - h / 2) ** 2) / half ** 2
        sky = 100 * (1 - 0.2 * r2) + 15 * (y - h / 2) / half          # Ecken −20 %, unten heller
        img = np.repeat(sky[..., None], 3, 2).astype(np.float32)
        img += np.random.default_rng(4).normal(0, 2, img.shape).astype(np.float32)
        img[50:150, 50:150] += 60                                     # helle Wolke oben links – wird ausgespart
        model, coef = livestack.sky_model(img, np.ones((h, w), bool))
        c = coef[1]
        self.assertAlmostEqual(c[0], 100, delta=2)
        self.assertAlmostEqual(-(c[3] + c[4]) / c[0], 0.2, delta=0.03)
        self.assertAlmostEqual(c[2], 15, delta=2)
        flat = livestack.flatten(img, np.ones((h, w), bool))
        self.assertLess(abs(float(np.median(flat[-20:, -20:, 1])) - 100), 3)   # Ecke wie die Mitte

    def test_analyse_findet_probleme_und_empfiehlt(self):
        import analysis
        lum = star_field(self.h, self.w, self.stars, noise=2)
        img = np.repeat(lum[..., None], 3, 2) - 250                  # Himmel ~50 ADU
        stats = [{"name": "LIGHT_x_%04d.CR2" % i, "temp": 38.0, "k": 0.5, "noise": 6.0, "bg": 50.0, "stars": 90,
                  "fwhm": 3.8, "rms": 0.2, "exposure": 30.0} for i in range(9)]
        moved = [("LIGHT_x_%04d.CR2" % i, "Ausrichtung fehlgeschlagen (90 Sterne gefunden)", 90) for i in (38, 39, 40)]
        snap = {"img": img.astype(np.float32), "covered": np.ones((self.h, self.w), bool), "frames": 9,
                "kind": "raw", "white": 13000.0, "stats": stats, "rejected": moved, "iso": 1600, "exposure": 30.0,
                "calib": {"bias": None, "offset": 2047, "dark": "MASTER-DARK_x.fits", "dark_temp": 26.0,
                          "dark_n": 20, "dark_exposure": 30.0, "thermal": 2.0, "dark_noise": 0.5, "hot": 900},
                "stack_noise": 6.0}                                    # kein Gewinn durchs Stapeln
        res = analysis.analyze(snap)
        titles = {i["title"]: i for i in res["items"]}
        self.assertIn("Kein Master-Bias für ISO 1600", titles)
        self.assertEqual(titles["Darks 12 °C kälter als die Lights"]["level"], "warn")
        self.assertTrue(any(t.startswith("Stapeln bringt weniger als erwartet") for t in titles))
        moved_item = titles["3 Bilder passen nicht zum Stapel – anderer Bildausschnitt?"]   # neu ausgerichtet
        self.assertIn("Ab 0038", moved_item["text"])
        self.assertIn("Neu beginnen", moved_item["advice"])
        self.assertEqual(res["items"][0]["level"], "warn")              # Wichtigstes zuerst
        self.assertTrue(all(i["advice"] for i in res["items"] if i["level"] == "warn"))

    def test_streckung_hintergrund_auf_ziel(self):
        rng = np.random.default_rng(1)
        img = (300 + rng.normal(0, 10, (200, 300, 3))).astype(np.float32)
        out = livestack.stretch(img, np.ones((200, 300), bool), (2.0, 1.0, 1.5), 13000, target=0.25)
        self.assertAlmostEqual(float(np.median(out)), 0.25 * 255, delta=3)

    def test_fits_hin_und_zurueck(self):
        d = tempfile.mkdtemp()
        cfa = np.arange(24, dtype=np.float32).reshape(4, 6) * 100 + 2047
        imaging.write_fits(os.path.join(d, "c.fits"), cfa, [("ISOSPEED", 1600, ""), ("EXPTIME", 30.0, "")])
        back, h = imaging.read_fits(os.path.join(d, "c.fits"))
        self.assertEqual(back.shape, (4, 6))
        self.assertLess(float(np.abs(back - cfa).max()), 0.01)
        self.assertEqual((h["ISOSPEED"], h["EXPTIME"], h["ROWORDER"]), (1600, 30.0, "BOTTOM-UP"))
        _, pos = imaging.read_fits_header(os.path.join(d, "c.fits"))
        with open(os.path.join(d, "c.fits"), "rb") as f:          # wie Siril: erste gespeicherte Zeile = unten
            f.seek(pos)
            first = np.frombuffer(f.read(6 * 4), ">f4") * imaging.FULL_SCALE
        self.assertLess(float(np.abs(first - cfa[-1]).max()), 0.01)
        rgb = np.random.default_rng(0).uniform(0, 9000, (5, 7, 3)).astype(np.float32)
        imaging.write_fits(os.path.join(d, "r.fits"), rgb, [])
        self.assertLess(float(np.abs(imaging.read_fits(os.path.join(d, "r.fits"))[0] - rgb).max()), 0.01)

    def test_alte_fits_werden_in_den_standard_gedreht(self):
        d = tempfile.mkdtemp()
        rgb = np.random.default_rng(1).uniform(0, 9000, (5, 7, 3)).astype(np.float32)
        p = os.path.join(d, "alt.fits")
        imaging.write_fits(p, rgb, [("ISOSPEED", 800, "ISO")])
        with open(p, "rb") as f:                                       # so schrieb 6D Studio bis 19.11.2026
            raw = bytearray(f.read())
        _, pos = imaging.read_fits_header(p)
        head = raw[:pos].replace(b"'BOTTOM-UP'", b"'TOP-DOWN' ")
        planes = np.frombuffer(bytes(raw[pos:pos + rgb.size * 4]), ">f4").reshape(3, 5, 7)[:, ::-1, :]
        with open(p, "wb") as f:
            f.write(bytes(head) + planes.astype(">f4").tobytes() + bytes(raw[pos + rgb.size * 4:]))
        self.assertLess(float(np.abs(imaging.read_fits(p)[0] - rgb).max()), 0.01)  # alt: richtig gelesen
        self.assertTrue(imaging.to_bottom_up(p))
        self.assertFalse(imaging.to_bottom_up(p))                      # schon gedreht
        back, h = imaging.read_fits(p)
        self.assertEqual((h["ROWORDER"], h["ISOSPEED"]), ("BOTTOM-UP", 800))
        self.assertLess(float(np.abs(back - rgb).max()), 0.01)


def write_master(lib, kind, iso, exposure, temp, date, shape=(8, 12), fnumber=None, focal=None):
    os.makedirs(lib.folder(kind), exist_ok=True)
    name = "M_%s_%d_%s_%s_%s_%s.fits" % (kind, iso, exposure, temp, date.replace(":", ""), fnumber)
    cards = [("ISOSPEED", iso, ""), ("EXPTIME", float(exposure), ""), ("CCD-TEMP", temp, ""),
             ("DATE-OBS", date, ""), ("NCOMBINE", 20, ""), ("INSTRUME", "Canon EOS 6D", "")]
    cards += [(k, float(v), "") for k, v in (("FNUMBER", fnumber), ("FOCALLEN", focal)) if v]
    imaging.write_fits(os.path.join(lib.folder(kind), name), np.zeros(shape, np.float32), cards)
    return name


@unittest.skipUnless(HAS_NUMPY, "braucht numpy (venv)")
class TestBibliothek(unittest.TestCase):
    """Reine Masters ohne Rohbilder (z. B. aus einer anderen Ablage kopiert): Auswahl für den Live-Stack."""

    def setUp(self):
        self.lib = calib.Library(tempfile.mkdtemp())
        w = write_master
        self.d30_15 = w(self.lib, "dark", 3200, 30, 15.0, "2026-11-10T22:00:00")
        self.d30_9 = w(self.lib, "dark", 3200, 30, 9.0, "2026-11-12T22:00:00")
        self.d60_10 = w(self.lib, "dark", 3200, 60, 10.0, "2026-11-12T23:00:00")
        self.d30_iso1600 = w(self.lib, "dark", 1600, 30, 10.0, "2026-11-12T23:00:00")
        self.b_old = w(self.lib, "bias", 3200, 0.00025, 20.0, "2026-01-01T12:00:00")
        self.b_new = w(self.lib, "bias", 3200, 0.00025, 20.0, "2026-10-01T12:00:00")

    def test_liste(self):
        names = [e["name"] for e in self.lib.list()]
        self.assertEqual(len(names), 6)
        e = self.lib.get("darks/" + self.d30_9)
        self.assertEqual((e["iso"], e["exposure"], e["temp"], e["n"], e["w"], e["h"]), (3200, 30.0, 9.0, 20, 12, 8))

    def pick(self, kind, iso=3200, exposure=30, temp=10.0, shape=None, optimize=False, **optics):
        meta = dict({"iso": iso, "exposure": exposure, "temp": temp, "model": "Canon EOS 6D",
                     "time": "2026-11-18 23:00:00"}, **optics)
        e, _ = saetze.Finder("/gibt/es/nicht", self.lib).pick(kind, meta, [], shape, optimize)
        return e and e["name"]

    def test_dark_gleiche_zeit_naechste_temperatur(self):
        self.assertEqual(self.pick("dark", shape=(8, 12)), self.d30_9)
        self.assertEqual(self.pick("dark", temp=14.0), self.d30_15)

    def test_dark_andere_zeit_nur_mit_optimierung(self):
        self.assertIsNone(self.pick("dark", exposure=45))
        self.assertEqual(self.pick("dark", exposure=45, optimize=True), self.d60_10)

    def test_iso_und_groesse_muessen_passen(self):
        self.assertIsNone(self.pick("dark", iso=6400))
        self.assertIsNone(self.pick("dark", shape=(912, 1368)))

    def test_bias_der_zeitlich_naechste(self):
        self.assertEqual(self.pick("bias"), self.b_new)

    def test_loeschen_nur_in_der_bibliothek(self):
        with self.assertRaises(ValueError):
            self.lib.path("../../etc/passwd")
        self.lib.delete("bias/" + self.b_old)
        self.assertEqual(len(self.lib.list()), 5)

    def test_angebote_vom_rechner(self):
        """Masters, die nur auf dem Rechner liegen: angeboten wird nur, was deutlich besser passt als alles hier."""
        there = calib.Library(tempfile.mkdtemp())
        near = write_master(there, "dark", 3200, 30, 10.0, "2026-11-14T22:00:00")        # nur 2 Tage näher als d30_9
        hot = write_master(there, "dark", 3200, 30, 25.0, "2026-11-12T22:00:00")
        iso = write_master(there, "dark", 800, 30, 10.0, "2026-11-12T22:00:00")
        bias = write_master(there, "bias", 800, 0.00025, 20.0, "2026-10-01T12:00:00")
        write_master(there, "bias", 3200, 0.00025, 20.0, "2026-11-17T12:00:00")
        shutil.copy(self.lib.path("darks/" + self.d30_9), there.folder("dark"))          # gibt es schon hier

        def offers(iso=3200, exposure=30, temp=10.0, shape=(8, 12), optimize=False, remote=there.shared):
            meta = {"iso": iso, "exposure": exposure, "temp": temp, "model": "Canon EOS 6D",
                    "time": "2026-11-18 23:00:00"}
            found, _ = saetze.Finder("/gibt/es/nicht", self.lib, remote=remote).offers(
                (), meta, [], shape, optimize, calib.SHARED)
            self.assertTrue(all(o["remote"] and o["id"].startswith("rechner:") for o in found))
            return [(o["kind"], o["id"].split("/")[1], o["instead"]) for o in found]
        self.assertEqual(offers(), [("bias", offers()[0][1], "20 × ISO 3200 vom 01.10.2026")])   # Bias 47 Tage näher
        self.assertEqual(offers(iso=800), [("bias", bias, None), ("dark", iso, None)])            # hier gibt es keine
        self.assertEqual(offers(iso=800, shape=(912, 1368)), [])                                  # andere Bildgröße
        self.assertEqual([o[1] for o in offers(temp=24.0) if o[0] == "dark"], [hot])              # hier zu kalt
        warmer = [o for o in offers(temp=24.0, optimize=True) if o[0] == "dark"]                  # 9 °C näher
        self.assertEqual(warmer, [("dark", hot, "20 × ISO 3200 · 30 s · 15 °C vom 10.11.2026")])
        self.assertEqual([o for o in offers(iso=800, exposure=0.5, optimize=True) if o[0] == "dark"], [])
        self.assertEqual(offers(remote=lambda: []), [])
        self.assertEqual(offers(remote=None), [])
        self.assertNotIn(near, str(offers()))
        b = saetze.Bestand("/gibt/es/nicht", self.lib)
        self.assertEqual(sorted(s["id"] for s in b.remote("dark", there.shared())),
                         sorted("rechner:darks/" + n for n in (near, hot, iso)))

    def test_fassungen_desselben_satzes(self):
        e = dict.fromkeys(("model", "iso", "exposure", "temp", "tmin", "tmax", "fnumber", "focal", "lens", "source"))
        a = dict(e, id="darks/a.fits", kind="dark", first="D1.CR2", date="2026-11-12T22:00:00", n=20, size=1,
                 created="2026-11-12T23:00:00")
        b = dict(a, id="darks/b.fits", n=30, created="2026-11-13T23:00:00")               # mit mehr Bildern neu gebaut
        fremd = dict(a, id="darks/c.fits", first=None)
        self.assertEqual([saetze.covers(b, a), saetze.covers(a, b), saetze.covers(a, a)], [True, False, True])
        self.assertFalse(saetze.covers(b, fremd))
        neu = dict(a, created="2026-11-14T23:00:00")                                      # gleicher Name, neu gebaut
        self.assertEqual([saetze.covers(a, neu), saetze.elsewhere([neu], [], [a])], [False, []])
        self.assertEqual([s["n"] for s in saetze.elsewhere([a, b, fremd], [], [a])], [30, 20])
        self.assertEqual([s["master"]["id"] for s in saetze.elsewhere([a, fremd], [], [b])], ["darks/c.fits"])

    def test_flat_nach_der_optik(self):
        w = write_master
        f4 = w(self.lib, "flat", 400, 0.02, 15.0, "2026-11-12T22:00:00", fnumber=4.0, focal=24.0)
        w(self.lib, "flat", 400, 0.02, 15.0, "2026-11-01T22:00:00", fnumber=4.0, focal=24.0)
        f28 = w(self.lib, "flat", 400, 0.01, 15.0, "2026-11-13T22:00:00", fnumber=2.8, focal=24.0)
        self.assertEqual(self.pick("flat", fnumber=4.0, focal=24.0), f4)                     # ISO egal, der nächste
        self.assertEqual(self.pick("flat", fnumber=2.8, focal=24.0), f28)
        self.assertIsNone(self.pick("flat", fnumber=8.0, focal=24.0))                        # keine passende Blende

    @unittest.skipUnless(HAS_RAWPY, "braucht rawpy (venv)")
    def test_zu_kurze_darks_sind_bias(self):
        meta = {"exposure": 1 / 4000, "iso": 3200, "temp": 24.0, "time": None, "model": "Canon EOS 6D"}
        frames = [("/gibt/es/nicht_%d.CR2" % i, dict(meta)) for i in range(3)]   # wird vor dem Laden abgelehnt
        with self.assertRaisesRegex(ValueError, "Bias"):
            calib.build_master(self.lib, "dark", frames, log=lambda *a: None)
        self.assertEqual(len(self.lib.list()), 6)


@unittest.skipUnless(HAS_NUMPY and HAS_RAWPY, "braucht numpy und rawpy (venv)")
class TestMasterUndStack(unittest.TestCase):
    """Echte RAW-Dateien vom Sensor-Simulator: Master bauen, dann Live-Stack mit Dark-Optimierung."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp(prefix="6d-ls-test-")
        cls.sensor, cls.stars = sim.Sensor(), sim.make_stars()

    def shot(self, name, seconds, temp, cap, sky_seconds=0.0, iso=1600, cosmic=False, panel=None, fnumber=2.8):
        dark = cap or panel is not None
        stars = [] if dark else sim.sky_stars(self.stars, sky_seconds)
        px = self.sensor.frame(seconds, iso, temp, sky=None if dark else (4, 9, 6.3), stars=stars, sigma=1.2,
                               panel=None if panel is None else tuple(panel * c for c in sim.PANEL_COLOR))
        if cosmic:
            px[500 * sim.RAW_W + 700] = sim.RAW_WHITE                   # Treffer kosmischer Strahlung
        t = datetime.datetime(2026, 11, 18, 23, 0) + datetime.timedelta(seconds=sky_seconds)
        meta = {"exposure": seconds, "iso": iso, "temp": temp, "time": t.strftime("%Y:%m:%d %H:%M:%S"),
                "fnumber": fnumber, "focal": 24.0, "lens": "Simulator 24mm"}
        path = os.path.join(self.dir, name)
        with open(path, "wb") as f:
            f.write(sim.dng_bytes(px, meta))
        return path

    def test_master_dark_und_live_stack(self):
        lib = calib.Library(os.path.join(self.dir, "Bibliothek"))
        darks = [self.shot("D%d.CR2" % i, 30, 18.0, True, cosmic=(i == 1)) for i in range(4)]
        bias = [self.shot("B%d.CR2" % i, 1 / 4000, 18.0, True) for i in range(4)]
        groups = saetze.group(darks)
        self.assertEqual([(s["iso"], s["exposure"], s["n"]) for s in groups], [(1600, 30.0, 4)])
        dark = calib.build_master(lib, "dark", groups[0]["frames"], log=lambda *a: None)
        self.assertEqual((dark["iso"], dark["exposure"], dark["temp"], dark["n"]), (1600, 30.0, 18.0, 4))
        self.assertTrue(dark["name"].startswith("MASTER-DARK_ISO1600_30s_18C_n4_"))
        data, _ = imaging.read_fits(lib.path(dark["id"]))
        self.assertLess(data[500, 700], 3000)                        # Ausreißer per κσ-Clipping verworfen
        calib.build_master(lib, "bias", saetze.group(bias, kind="bias")[0]["frames"], log=lambda *a: None)

        logs = []
        ls = livestack.LiveStack(saetze.Finder(self.dir, lib), os.path.join(self.dir, "live"), {"satellites": False},
                                 log=logs.append)
        for i in range(3):                                           # Lights 6 °C kälter → k ≈ 0,5
            ls.add(self.shot("L%d.CR2" % i, 30, 12.0, False, sky_seconds=i * 900))
        ls.finish()
        st = self.wait(ls)
        self.assertEqual((st["frames"], st["rejected"], st["kind"]), (3, 0, "raw"), st["history"])
        self.assertTrue(st["calib"]["dark"].startswith("MASTER-DARK") and st["calib"]["bias"])
        ks = [h["k"] for h in st["history"]]
        self.assertTrue(all(abs(k - 0.5) < 0.06 for k in ks), ks)
        rot = sorted(h["rot"] for h in st["history"])                 # 15 min Erddrehung = 3,76°
        self.assertAlmostEqual(rot[0], -2 * 360 * 900 / 86164.1, delta=0.05)
        self.assertTrue(ls.png and ls.png.startswith(b"\x89PNG"))
        self.assertTrue(st["saved"] and os.path.exists(os.path.join(self.dir, "live", st["saved"][0])))
        titles = [i["title"] for i in st["analysis"]["items"]]      # Analyse läuft am Ende von selbst
        self.assertIn("Darks 6 °C wärmer als die Lights", titles)
        self.assertTrue(any(t.startswith("Hintergrund unten") for t in titles), titles)   # Lichtverschmutzung
        self.assertTrue(any(t.startswith("Ecken") and "Vignettierung" in t for t in titles), titles)   # ohne Flat

    def wait(self, ls, ready=lambda st: st["done"], timeout=60):
        end = time.time() + timeout
        while time.time() < end and not ready(ls.status()):
            time.sleep(0.05)
        self.assertTrue(ready(ls.status()), ls.status())
        return ls.status()

    def run_stack(self, lib, opts, n=3, fnumber=2.8, tag="L"):
        ls = livestack.LiveStack(saetze.Finder(self.dir, lib), os.path.join(self.dir, "live-" + tag), opts,
                                 log=lambda *a: None)
        for i in range(n):
            ls.add(self.shot("%s%d.CR2" % (tag, i), 30, 12.0, False, sky_seconds=i * 300, fnumber=fnumber))
        ls.finish()
        return self.wait(ls)

    def test_flat_master_mit_dark_flat_und_korrektur(self):
        lib = calib.Library(os.path.join(self.dir, "Bibliothek-Flat"))
        darkflats = [self.shot("DF%d.CR2" % i, 0.01, 15.0, True, iso=400) for i in range(4)]
        df = calib.build_master(lib, "darkflat", saetze.group(darkflats, kind="darkflat")[0]["frames"],
                                log=lambda *a: None)
        self.assertTrue(df["name"].startswith("MASTER-DARKFLAT_ISO400_"))
        levels = (5000, 5800, 4600, 5400)                             # Av: jedes Flat etwas anders hell
        flats = [self.shot("F%d.CR2" % i, 0.011, 15.0, False, iso=400, panel=lv) for i, lv in enumerate(levels)]
        flat = calib.build_master(lib, "flat", saetze.group(flats, kind="flat")[0]["frames"], log=lambda *a: None,
                                  source="Sitzung", flatcal=df)
        self.assertEqual(flat["flatcal"], df["name"])                 # Dark-Flat statt Bias abgezogen
        self.assertEqual((flat["fnumber"], flat["focal"], flat["lens"]), (2.8, 24.0, "Simulator 24mm"))
        self.assertTrue(flat["name"].startswith("MASTER-FLAT_24mm_f2.8_ISO400_n4_"), flat["name"])
        self.assertAlmostEqual(flat["level"], 5000 / (sim.RAW_WHITE - sim.RAW_BLACK), delta=0.03)
        self.assertGreater(flat["vignette"], 0.15)                    # Simulator: Ecken bis −30 %
        norm = livestack.normalize_flat(imaging.read_fits(lib.path(flat["id"]))[0])
        h, w = norm.shape
        self.assertAlmostEqual(float(np.median(norm[h // 2 - 50:h // 2 + 50, w // 2 - 50:w // 2 + 50])), 1.0,
                               delta=0.02)
        for i in (0, 1):                                              # je Farbkanal normiert (Farbe bleibt)
            for j in (0, 1):
                ch = norm[h // 2 - 40 + i:h // 2 + 40:2, w // 2 - 40 + j:w // 2 + 40:2]
                self.assertAlmostEqual(float(np.median(ch)), 1.0, delta=0.03)
        dy, dx = int(sim.DUST[1] * sim.RAW_H), int(sim.DUST[0] * sim.RAW_W)
        self.assertLess(float(np.median(norm[dy - 3:dy + 3, dx + 13:dx + 15])), 0.95)    # Staubring im Flat

        with_flat = self.run_stack(lib, {"satellites": False, "dark": "none", "flat": "auto"}, tag="LF")
        self.assertEqual(with_flat["calib"]["flat"], flat["name"])
        items = {i["title"]: i for i in with_flat["analysis"]["items"]}
        ok = [t for t in items if t.startswith("Flat gleicht die Vignettierung aus")]
        self.assertTrue(ok, list(items))
        other = self.run_stack(lib, {"satellites": False, "dark": "none", "flat": "auto"}, n=2, fnumber=4.0, tag="L4")
        self.assertIsNone(other["calib"]["flat"])                     # f/4: der f/2.8-Flat passt nicht
        self.assertIn("gehören zu einer anderen Optik", other["calib"]["flat_text"])

    def test_flats_anbieten_und_neu_stapeln(self):
        """Vorgabe: Passende Flats werden angeboten, nicht von selbst genommen. Wer sie nimmt, bekommt alle bisherigen
        Lights neu gestapelt – während der Stapel läuft und auch, wenn er schon beendet ist."""
        base = os.path.join(self.dir, "Astro")
        lib = calib.Library(os.path.join(base, calib.LIBRARY_FOLDER))
        os.makedirs(os.path.join(base, "2026-11-01_A", "flats"))
        for i in range(3):
            self.shot("Astro/2026-11-01_A/flats/F%d.CR2" % i, 0.01, 15.0, False, iso=400, panel=5000)
        logs = []
        ls = livestack.LiveStack(saetze.Finder(base, lib, log=logs.append), os.path.join(self.dir, "live-A"),
                                 {"satellites": False}, log=logs.append)
        ls.add(self.shot("A0.CR2", 30, 12.0, False))
        st = self.wait(ls, lambda st: st["offers"])                    # schon nach dem ersten Light
        offer = st["offers"][0]
        self.assertEqual((offer["kind"], offer["fits"], st["calib"]["flat"], st["frames"]), ("flat", True, None, 1))
        self.assertIn("Flats passen: 3 × ISO 400", offer["text"])
        self.assertEqual(lib.list(), [])                               # angeboten heißt: noch kein Master gebaut
        ls.add(self.shot("A1.CR2", 30, 12.0, False, sky_seconds=300))
        self.wait(ls, lambda st: st["frames"] == 2)
        self.assertEqual(ls.use("flat", offer["id"]), 2)
        st = self.wait(ls, lambda st: st["frames"] == 2 and not st["busy"])
        self.assertTrue(st["calib"]["flat"].startswith("MASTER-FLAT_24mm_f2.8_ISO400_n3_"))
        self.assertIn("Flats gewählt: 3 × ISO 400", st["calib"]["flat_text"])
        self.assertEqual((st["offers"], st["rejected"], st["total"], st["round"]), ([], 0, 2, 1))
        ls.add(self.shot("A2.CR2", 30, 12.0, False, sky_seconds=600))
        self.wait(ls, lambda st: st["frames"] == 3)                    # neue Lights gehen im selben Stapel weiter
        ls.finish()
        st = self.wait(ls)
        first = st["saved"][0]
        time.sleep(1.1)                                                # Dateiname auf die Sekunde genau
        self.assertEqual(ls.use("flat", "none"), 3)                    # nach dem Ende: neu stapeln, neu speichern
        st = self.wait(ls, lambda st: st["done"] and len(st["saved"]) == 2)
        self.assertEqual((st["frames"], st["calib"]["flat"], st["exposure"]), (3, None, 90.0))
        self.assertNotEqual(first, st["saved"][1])
        self.assertEqual(ls.use("flat", "none"), 0)                    # nichts zu ändern: nicht noch einmal
        self.assertTrue(ls.status()["done"])

    def test_darks_kommen_erst_waehrend_des_stapelns(self):
        """Beim ersten Light gab es noch keine passenden Darks: Sobald welche da sind, bietet der Live-Stack sie an."""
        base = os.path.join(self.dir, "Astro-Darks")
        lib = calib.Library(os.path.join(base, calib.LIBRARY_FOLDER))
        ls = livestack.LiveStack(saetze.Finder(base, lib, log=lambda *a: None), os.path.join(self.dir, "live-D"),
                                 {"flat": "none"}, log=lambda *a: None)
        for i in range(2):
            ls.add(self.shot("K%d.CR2" % i, 30, 12.0, False, sky_seconds=300 * i))
        st = self.wait(ls, lambda st: st["frames"] == 2 and not st["looking"])
        self.assertEqual((st["calib"]["dark"], st["offers"]), (None, []))
        self.assertIn("Keine passenden Darks", st["calib"]["dark_text"])
        os.makedirs(os.path.join(base, "2026-11-19_Darks", "darks"))
        for i in range(3):
            self.shot("Astro-Darks/2026-11-19_Darks/darks/D%d.CR2" % i, 30, 13.0, True)
        ls.look()                                                      # ruft das Studio nach jeder Serie auf
        offer = self.wait(ls, lambda st: st["offers"])["offers"][0]
        self.assertEqual((offer["kind"], offer["temp"]), ("dark", 13.0))
        self.assertEqual(ls.use("dark", offer["id"]), 2)
        ls.finish()
        st = self.wait(ls)
        self.assertTrue(st["calib"]["dark"].startswith("MASTER-DARK_ISO1600_30s_13C_n3_"))
        self.assertTrue(all("k" in h for h in st["history"]), st["history"])

    def test_jedes_light_nach_seinen_daten(self):
        """Wechselt die ISO im laufenden Stapel, gelten für dieses Light andere Darks. Dasselbe Bild zählt nur einmal,
        und nach „Neu beginnen“ wählt er von vorn."""
        base = os.path.join(self.dir, "Astro-ISO")
        lib = calib.Library(os.path.join(base, calib.LIBRARY_FOLDER))
        for iso in (800, 1600):
            os.makedirs(os.path.join(base, "2026-11-01_ISO%d" % iso, "darks"))
            for i in range(3):
                self.shot("Astro-ISO/2026-11-01_ISO%d/darks/D%d.CR2" % (iso, i), 30, 12.0, True, iso=iso)
        ls = livestack.LiveStack(saetze.Finder(base, lib, log=lambda *a: None), os.path.join(self.dir, "live-I"),
                                 {"flat": "none"}, log=lambda *a: None)
        for n, iso in enumerate((1600, 800), 1):
            path = self.shot("I%d.CR2" % n, 30, 12.0, False, sky_seconds=300 * n, iso=iso)
            self.assertTrue(ls.add(path))
            st = self.wait(ls, lambda st, n=n: len(st["history"]) == n)
            self.assertTrue(st["calib"]["dark"].startswith("MASTER-DARK_ISO%d_30s_12C_n3_" % iso), st["calib"])
            self.assertFalse(ls.add(path))                             # schon im Stapel
        self.assertEqual((st["frames"], st["total"]), (2, 2))
        self.assertLess(st["history"][0]["s"], 5)                      # ohne die Zeit, die der Master gebraucht hat
        ls.reset()
        self.assertEqual((ls.status()["calib"], ls.status()["total"]), ({}, 0))
        self.assertTrue(ls.add(path))                                  # im neuen Stapel zählt es wieder
        ls.finish()
        st = self.wait(ls)
        self.assertEqual((st["frames"], ls.add(path)), (1, False))     # beendet: nimmt keine mehr an


if __name__ == "__main__":
    unittest.main()
