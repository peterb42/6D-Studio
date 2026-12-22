"""Bänder und Gradient entfernen (studio/himmel.py) an nachgemachten Stapeln: Dunstbänder, Stadtlicht, Sterne, Nebel."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "studio"), os.path.join(ROOT, "tests")]

import himmel  # noqa: E402
import imaging  # noqa: E402

np = imaging.np
W, H = 1800, 1200                                # ein Drittel der 6D: Kacheln von 4 Pixeln
NEBULA = {"x": 0.3, "y": 0.6, "rx": 0.09, "ry": 0.13}


def blob(x0, y0, sx, sy):
    y, x = np.mgrid[0:H, 0:W]
    return np.exp(-0.5 * (((x - x0 * W) / sx) ** 2 + ((y - y0 * H) / sy) ** 2))


def scene(nebula=25.0, bands=3.0, gradient=15.0, pattern=0.0, seed=1):
    """→ (Stapel in ADU, Anteil des Nebels). Himmel 40/50/30 ADU, Rauschen 3 ADU."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W] / float(W)
    haze = gradient * (x + 0.6 * y) + bands * np.sin(2 * np.pi * (x + 0.7 * y) * 6)
    neb = nebula * blob(NEBULA["x"], NEBULA["y"], 45, 45)
    img = np.stack([40 + haze * 0.9 + neb, 50 + haze + neb * 0.5, 30 + haze * 0.6 + neb * 0.5], -1)
    img += rng.normal(0, 3, img.shape)
    if pattern:
        img += rng.normal(0, pattern, (1, W, 1)) + rng.normal(0, pattern, (H, 1, 1))
    for sx, sy, peak in zip(rng.integers(10, W - 10, 400), rng.integers(10, H - 10, 400), rng.pareto(1.2, 400) * 60):
        cut = np.s_[max(0, sy - 8):sy + 9, max(0, sx - 8):sx + 9]
        yy, xx = np.mgrid[cut]
        img[cut] += (min(peak, 9000) * np.exp(-0.5 * ((xx - sx) ** 2 + (yy - sy) ** 2) / 1.7 ** 2))[..., None]
    return img.astype(np.float32), neb


def unrest(a, keep=None):
    """Streuung großer Kacheln (Median) – ohne Sterne und Rauschen bleiben Bänder und Gradient."""
    b = himmel.tiles(a, 40)[..., 1]
    return float(b[~keep[20::40, 20::40][:b.shape[0], :b.shape[1]]].std() if keep is not None else b.std())


@unittest.skipUnless(np is not None, "braucht numpy (venv)")
class TestHimmel(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="6d-himmel-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def fits(self, img, name="ergebnis_30s.fit"):
        path = os.path.join(self.tmp, name)
        imaging.write_fits(path, img, [("OBJECT", "M42", None), ("FOCALLEN", 135.0, None), ("EXPTIME", 30.0, None)])
        return path

    def run_on(self, img, **kw):
        path = self.fits(img)
        res = himmel.flatten(path, himmel.dest_for(path), **kw)
        return imaging.read_image(res["path"])[0], res

    def test_baender_und_gradient_weg_nebel_bleibt(self):
        img, neb = scene()
        flat, res = self.run_on(img, regions=[NEBULA], pattern=False)
        keep = himmel.region_mask((H, W), [dict(NEBULA, rx=0.11, ry=0.16)])
        self.assertGreater(unrest(img, keep), 3.0)
        self.assertLess(unrest(flat, keep), 0.35)                   # 1/10 des Pixelrauschens
        self.assertLess(res["after"], res["before"] / 20)
        core = neb > 12
        sky = ~keep
        for c, part in enumerate((1.0, 0.5, 0.5)):                  # Helligkeit des Nebels über dem Himmel
            got = np.median(flat[..., c][core]) - np.median(flat[..., c][sky])
            self.assertAlmostEqual(got, part * np.median(neb[core]), delta=1.2)
            self.assertAlmostEqual(float(np.median(flat[..., c])), float(np.median(img[..., c])), delta=0.6)

    def test_sterne_bleiben(self):
        img, _ = scene(nebula=0)
        flat, _ = self.run_on(img, pattern=False)
        bright = img[..., 1] > 1000
        self.assertGreater(int(bright.sum()), 20)
        self.assertLess(float(np.abs(flat - img)[bright].max()), 25)       # nur der Himmel darunter geht ab

    def test_ohne_schutz_verschwindet_schwacher_nebel(self):
        """Das Verfahren kann schwache Nebel nicht von Dunst unterscheiden – deshalb die geschützten Bereiche."""
        img, neb = scene(nebula=1.2, bands=0, gradient=0)
        core = neb > 0.8
        rise = lambda a: float(a[..., 0][core].mean() - np.median(a[..., 0]))      # noqa: E731
        self.assertLess(rise(self.run_on(img, pattern=False)[0]), 0.4 * rise(img))
        self.assertGreater(rise(self.run_on(img, regions=[NEBULA], pattern=False)[0]), 0.8 * rise(img))

    def test_nur_gradient_laesst_struktur_stehen(self):
        img, _ = scene(nebula=0, bands=3.0, gradient=20.0)
        flat, _ = self.run_on(img, mode="gradient", pattern=False)
        only_bands, _ = scene(nebula=0, bands=3.0, gradient=0.0)
        self.assertAlmostEqual(unrest(flat), unrest(only_bands), delta=0.5)
        wide, _ = self.run_on(img, mode="breit", pattern=False)
        fine, _ = self.run_on(img, mode="fein", pattern=False)
        self.assertLess(unrest(fine), unrest(wide) + 0.05)
        self.assertLess(unrest(wide), unrest(flat))

    def test_zeilen_und_spaltenmuster(self):
        img, _ = scene(nebula=0, pattern=0.8)
        lines = lambda a: float(np.median(a[..., 1], axis=0).std())                 # noqa: E731
        plain, _ = self.run_on(img, pattern=False)
        clean, res = self.run_on(img, pattern=True)
        self.assertGreater(lines(plain), 0.7)
        self.assertLess(lines(clean), 0.35)
        self.assertGreater(res["pattern"], 0.7)

    def test_xisf_behaelt_kopf_und_maske(self):
        import xisf_helper
        img, _ = scene()
        src = xisf_helper.write_xisf(os.path.join(self.tmp, "wbpp_9x30s.xisf"), img / imaging.FULL_SCALE,
                                     [("OBJECT", "'M42'"), ("EXPTIME", "30.0")])
        dest = himmel.dest_for(src)
        self.assertEqual(os.path.basename(dest), "wbpp_9x30s_ohne-gradient.xisf")
        himmel.flatten(src, dest, [NEBULA])
        with open(src, "rb") as a, open(dest, "rb") as b:
            old, new = a.read(), b.read()
        pos, size = xisf_helper.DATA_POS, W * H * 3 * 4
        self.assertEqual(len(old), len(new))
        self.assertEqual((old[:pos], old[pos + size:]), (new[:pos], new[pos + size:]))
        self.assertNotEqual(old[pos:pos + size], new[pos:pos + size])
        flat, header = imaging.read_image(dest)
        self.assertEqual(header["OBJECT"], "M42")
        self.assertLess(unrest(flat, himmel.region_mask((H, W), [dict(NEBULA, rx=0.11, ry=0.16)])), 0.35)
        self.assertFalse([n for n in os.listdir(self.tmp) if n.endswith(".tmp")])
        # komprimiert: die Bilddaten lassen sich nicht an Ort und Stelle ersetzen → FITS
        src = xisf_helper.write_xisf(os.path.join(self.tmp, "z.xisf"), img / imaging.FULL_SCALE,
                                     [("OBJECT", "'M42'")], compression="zlib")
        res = himmel.flatten(src, himmel.dest_for(src))
        self.assertTrue(res["path"].endswith("z_ohne-gradient.fit"))
        self.assertEqual(imaging.read_image(res["path"])[1]["OBJECT"], "M42")

    def test_fits_behaelt_die_aufnahmedaten(self):
        path = self.fits(scene()[0])
        dest = himmel.flatten(path, himmel.dest_for(path), mode="gradient")["path"]
        old, new = imaging.image_header(path), imaging.image_header(dest)
        self.assertEqual(old, new)

    def test_vorschlaege(self):
        """Nebel und die Höfe der hellsten Sterne – aber nie ein Dunstband."""
        for seed in (1, 2, 3):
            img, _ = scene(seed=seed)
            found = himmel.suggest(*self.raster(img))
            hit = [r for r in found if abs(r["x"] - NEBULA["x"]) < 0.02 and abs(r["y"] - NEBULA["y"]) < 0.02]
            self.assertEqual(len(hit), 1, found)
            self.assertEqual({type(v) for r in found for v in r.values()}, {float})
            for r in found:
                if r is not hit[0]:
                    self.assertGreater(float(img[himmel.region_mask((H, W), [r])].max()), 2000, r)

    @staticmethod
    def raster(img):
        sc = himmel.Scale(W)
        return himmel.tiles(img, sc.k), sc

    def test_vorschau(self):
        img, _ = scene()
        t = himmel.load_tiles(self.fits(img))
        for mode in himmel.MODES:
            self.assertTrue(himmel.preview(*t, [NEBULA], mode).startswith(b"\x89PNG"))

    def test_unbrauchbares(self):
        path = self.fits(scene()[0])
        for kw in ({"mode": "x"}, {"regions": [{"x": 0.5}]}, {"regions": [dict(NEBULA, rx=0)]},
                   {"regions": [dict(NEBULA, x=float("nan"))]}, {"regions": [NEBULA] * 41}):
            with self.assertRaises(ValueError, msg=str(kw)):
                himmel.flatten(path, himmel.dest_for(path), **kw)
        with self.assertRaisesRegex(ValueError, "Zu wenig freier Himmel"):
            himmel.flatten(path, himmel.dest_for(path), [{"x": 0.5, "y": 0.5, "rx": 0.75, "ry": 0.75}])
        self.assertFalse(os.path.exists(himmel.dest_for(path)))
        imaging.write_fits(path, np.ones((400, 600), np.float32), [])
        with self.assertRaisesRegex(ValueError, "farbig"):
            himmel.flatten(path, himmel.dest_for(path))


if __name__ == "__main__":
    unittest.main()
