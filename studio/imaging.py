"""Bilddaten für Live-Stack und Kalibrier-Bibliothek: RAW, JPEG und FITS lesen, FITS und PNG schreiben, Metadaten.

numpy und rawpy sind optional (venv: requirements.txt). Ohne sie läuft das Studio wie bisher, nur Live-Stack und
Master-Erstellung sind aus. Metadaten (ISO, Zeit, Sensortemperatur) und FITS-Köpfe lesen geht auch ohne.
JPEGs dekodieren und Vorschaubilder rechnen: auf dem Mac mit sips (gehört zu macOS), sonst mit Pillow.

Konventionen:
  * RAW-Daten bleiben ungestreckt in ADU (Kamerawerte, inkl. Schwarzwert ~2047 bei der 6D). Das Bayer-Muster wird
    beim Lesen auf RGGB gebracht (ggf. eine Zeile/Spalte weg) – Masters und Lights passen dadurch immer zueinander.
  * FITS: 32-Bit-Gleitkomma, Werte 0…1 = ADU / 65535 wie bei Siril, Zeilen von unten (ROWORDER = 'BOTTOM-UP',
    FITS-Standard – so liest Siril). Beim Lesen zählt ROWORDER; PixInsight schreibt 'TOP-DOWN'.
  * XISF (PixInsight, WBPP-Masters) nur lesen: Vorschau und Aufnahmedaten in der Bildverwaltung.
"""
import io
import os
import struct
import subprocess
import sys
import tempfile
import threading
import zlib

try:
    import numpy as np
except ImportError:                 # System-Python ohne venv
    np = None
try:
    import rawpy
except ImportError:
    rawpy = None
try:
    from PIL import Image, ImageOps
except ImportError:                 # auf dem Mac nicht nötig
    Image = ImageOps = None

MACOS = sys.platform == "darwin"    # sips vorhanden
RAW_EXT = (".cr2", ".cr3", ".dng", ".nef", ".arw", ".raf", ".orf", ".rw2")
JPEG_EXT = (".jpg", ".jpeg")
FITS_EXT = (".fit", ".fits", ".fts")
FULL_SCALE = 65535.0

# Sensortemperatur im Canon-MakerNote (CameraInfo, Tag 0x000d): Byte-Position je Modell, Wert − 128 = °C.
# Für die 6D an einer echten CR2 geprüft: ISO, Blende und Zeit an 0x06/0x03/0x04 stimmen mit den EXIF-Werten.
CANON_TEMP_OFFSET = {"Canon EOS 6D": 0x1B}


def missing():
    """None, wenn Live-Stack und Master-Erstellung möglich sind – sonst ein Hinweis für die Oberfläche."""
    gone = [n for n, m in (("numpy", np), ("rawpy", rawpy)) if m is None]
    if gone:
        return "%s fehlt – einmalig: .venv/bin/pip install -r requirements.txt" % " und ".join(gone)
    return None


def kind_of(path):
    ext = os.path.splitext(path)[1].lower()
    return "raw" if ext in RAW_EXT else "jpeg" if ext in JPEG_EXT else "fits" if ext in FITS_EXT else None


# ---------------------------------------------------------------- Metadaten (nur Standardbibliothek)
_TIFF_SIZE = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8, 13: 4}


def _ifd(d, bo, off):
    n = struct.unpack_from(bo + "H", d, off)[0]
    tags = {}
    for i in range(n):
        p = off + 2 + 12 * i
        tag, typ, cnt = struct.unpack_from(bo + "HHI", d, p)
        voff = p + 8
        if _TIFF_SIZE.get(typ, 1) * cnt > 4:
            voff = struct.unpack_from(bo + "I", d, voff)[0]
        tags[tag] = (typ, cnt, voff)
    return tags


def _val(d, bo, entry):
    typ, cnt, off = entry
    if typ == 2:
        return d[off:off + cnt].split(b"\0")[0].decode("latin-1").strip()
    if typ == 3:
        vals = struct.unpack_from(bo + "%dH" % cnt, d, off)
    elif typ in (4, 13):
        vals = struct.unpack_from(bo + "%dI" % cnt, d, off)
    elif typ in (5, 10):
        raw = struct.unpack_from(bo + ("%dI" if typ == 5 else "%di") % (2 * cnt), d, off)
        vals = [a / b if b else 0.0 for a, b in zip(raw[::2], raw[1::2])]
    elif typ in (1, 7):
        vals = d[off:off + cnt]
    else:
        return None
    return vals[0] if cnt == 1 else list(vals)


def read_meta(path):
    """ISO, Belichtungszeit, Aufnahmezeit, Kamera, Sensortemperatur und Optik (Blende, Brennweite, Objektiv) aus
    CR2/DNG/JPEG (EXIF) – ohne numpy. Manuelle Objektive melden keine Blende (dann None)."""
    meta = {"iso": None, "exposure": None, "time": None, "model": None, "temp": None,
            "fnumber": None, "focal": None, "lens": None}
    try:
        with open(path, "rb") as f:
            d = f.read(4 << 20)                      # Kopf, EXIF und MakerNote stehen vorn
        if d[:2] == b"\xff\xd8":                     # JPEG: TIFF-Block im APP1-Segment „Exif“
            i = d.find(b"Exif\0\0", 0, 1 << 16)
            if i < 0:
                return meta
            d = d[i + 6:]
        bo = {b"II": "<", b"MM": ">"}[d[:2]]
        ifd0 = _ifd(d, bo, struct.unpack_from(bo + "I", d, 4)[0])
        if 0x110 in ifd0:
            meta["model"] = _val(d, bo, ifd0[0x110])
        if 0x8769 not in ifd0:
            return meta
        exif = _ifd(d, bo, _val(d, bo, ifd0[0x8769]))
        if 0x829A in exif:
            meta["exposure"] = float(_val(d, bo, exif[0x829A]))
        if 0x8827 in exif:
            iso = _val(d, bo, exif[0x8827])
            meta["iso"] = int(iso[0] if isinstance(iso, list) else iso)
        if 0x9003 in exif:
            t = _val(d, bo, exif[0x9003])           # „2026:11:18 23:14:05“
            meta["time"] = t[:10].replace(":", "-") + t[10:] if len(t) >= 19 else t
        if 0x9400 in exif:                           # EXIF 2.31 „Temperature“
            meta["temp"] = round(float(_val(d, bo, exif[0x9400])), 1)
        if 0x829D in exif:                           # FNumber
            f = float(_val(d, bo, exif[0x829D]))
            meta["fnumber"] = round(f, 1) if f > 0 else None
        if 0x920A in exif:                           # FocalLength
            f = float(_val(d, bo, exif[0x920A]))
            meta["focal"] = round(f, 1) if f > 0 else None
        if 0xA434 in exif:                           # LensModel
            lens = str(_val(d, bo, exif[0xA434])).strip()
            meta["lens"] = lens or None
        pos = CANON_TEMP_OFFSET.get(meta["model"])
        if pos is not None and 0x927C in exif:
            maker = _ifd(d, bo, exif[0x927C][2])
            if 0x000D in maker:
                _, cnt, off = maker[0x000D]
                if cnt > pos:
                    t = d[off + pos] - 128
                    if -40 <= t <= 85:
                        meta["temp"] = float(t)
    except (OSError, KeyError, struct.error, ValueError, IndexError, TypeError):
        pass
    return meta


_meta_cache, _meta_lock = {}, threading.Lock()


def meta_cached(path):
    """read_meta, gemerkt nach Änderungszeit. Fehlt die Datei, sind alle Werte None."""
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return read_meta(path)
    with _meta_lock:
        hit = _meta_cache.get(path)
    if hit and hit[0] == mtime:
        return hit[1]
    meta = read_meta(path)
    with _meta_lock:
        _meta_cache[path] = (mtime, meta)
    return meta


# ---------------------------------------------------------------- FITS (Kopf ohne numpy)
def _card(key, value, comment=""):
    if isinstance(value, bool):
        v = "%20s" % ("T" if value else "F")
    elif isinstance(value, int):
        v = "%20d" % value
    elif isinstance(value, float):
        s = "%.10G" % value
        v = "%20s" % (s if any(c in s for c in ".EN") else s + ".0")
    else:
        v = "'%-8s'" % str(value).replace("'", "''")[:68]
    text = "%-8s= %s" % (key[:8].upper(), v)
    if comment:
        text += " / " + comment
    return text[:80].ljust(80)


def read_fits_header(path):
    """→ (Kopf als dict, Position der Daten). Reicht für die Bibliotheksliste."""
    header, pos = {}, 0
    with open(path, "rb") as f:
        while True:
            block = f.read(2880)
            if len(block) < 2880:
                raise ValueError("FITS-Kopf unvollständig: %s" % path)
            pos += 2880
            for i in range(0, 2880, 80):
                card = block[i:i + 80].decode("ascii", "replace")
                key = card[:8].strip()
                if key == "END":
                    return header, pos
                if card[8:10] != "= ":
                    continue
                header[key] = _fits_value(card[10:])


def _fits_value(raw):
    """Wert einer FITS-Karte (auch eines FITSKeyword in XISF): 'Text', T/F, Zahl; Kommentar nach / fällt weg."""
    raw = raw.strip()
    if raw.startswith("'"):
        end = raw.find("'", 1)
        while end > 0 and raw[end:end + 2] == "''":
            end = raw.find("'", end + 2)
        return raw[1:end if end > 0 else None].replace("''", "'").rstrip()
    raw = raw.split("/")[0].strip()
    if raw in ("T", "F"):
        return raw == "T"
    try:
        return int(raw)
    except ValueError:
        try:
            return float(raw)
        except ValueError:
            return raw


def write_fits(path, data, cards):
    """data in ADU: (H, W) für CFA oder (H, W, 3) für RGB. cards: [(Schlüssel, Wert, Kommentar), …]."""
    arr = np.asarray(data, np.float32) / FULL_SCALE
    if arr.ndim == 3:
        arr = arr.transpose(2, 0, 1)                 # FITS-Achsen: Spalten, Zeilen, Ebenen
    arr = arr[..., ::-1, :]                          # FITS-Standard: erste Zeile = unten (wie Siril RAWs einliest)
    shape = arr.shape[::-1]
    head = [_card("SIMPLE", True, "FITS"), _card("BITPIX", -32, "32-Bit-Gleitkomma"),
            _card("NAXIS", len(shape))]
    head += [_card("NAXIS%d" % (i + 1), n) for i, n in enumerate(shape)]
    head += [_card("BZERO", 0.0), _card("BSCALE", 1.0), _card("ROWORDER", "BOTTOM-UP", "erste Zeile = unten")]
    head += [_card(k, v, c) for k, v, c in cards if v is not None]
    text = "".join(head) + "END".ljust(80)
    text += " " * (-len(text) % 2880)
    body = arr.astype(">f4").tobytes()
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(text.encode("ascii"))
        f.write(body)
        f.write(b"\0" * (-len(body) % 2880))
    os.replace(tmp, path)


def read_fits(path):
    """→ (Daten in ADU als float32: (H, W) oder (H, W, 3), Kopf)."""
    header, pos = read_fits_header(path)
    shape = [header["NAXIS%d" % (i + 1)] for i in range(header["NAXIS"])][::-1]
    dtype = {8: ">u1", 16: ">i2", 32: ">i4", -32: ">f4", -64: ">f8"}[header["BITPIX"]]
    count = 1
    for n in shape:
        count *= n
    with open(path, "rb") as f:
        f.seek(pos)
        arr = np.frombuffer(f.read(count * np.dtype(dtype).itemsize), dtype).reshape(shape).astype(np.float32)
    arr = arr * header.get("BSCALE", 1.0) + header.get("BZERO", 0.0)
    if header["BITPIX"] < 0:
        arr *= FULL_SCALE                            # 0…1 → ADU
    if header.get("ROWORDER", "BOTTOM-UP") != "TOP-DOWN":      # ohne Angabe: FITS-Standard (unten zuerst)
        arr = arr[..., ::-1, :]
    if arr.ndim == 3:
        arr = np.ascontiguousarray(arr.transpose(1, 2, 0))
    return arr.astype(np.float32), header


def to_bottom_up(path):
    """Ältere FITS von 6D Studio (ROWORDER = TOP-DOWN) an Ort und Stelle in den Standard drehen – Siril liest Zeile
    für Zeile von unten und dreht nicht selbst; ein Master läge sonst gespiegelt über den Lights. Kopf und Werte
    bleiben sonst gleich, ohne numpy. → True, wenn gedreht wurde."""
    header, pos = read_fits_header(path)
    if header.get("ROWORDER") != "TOP-DOWN":
        return False
    width, height = header["NAXIS1"], header["NAXIS2"]
    planes = header.get("NAXIS3", 1) if header["NAXIS"] >= 3 else 1
    row = width * abs(header["BITPIX"]) // 8
    with open(path, "rb") as f:
        head = bytearray(f.read(pos))
        data = f.read(row * height * planes)
        rest = f.read()
    for i in range(0, len(head), 80):
        if head[i:i + 8].decode("ascii", "replace").strip() == "ROWORDER":
            head[i:i + 80] = _card("ROWORDER", "BOTTOM-UP", "erste Zeile = unten").encode("ascii")
            break
    out = bytearray()
    for p in range(planes):
        plane = data[p * row * height:(p + 1) * row * height]
        for r in range(height - 1, -1, -1):
            out += plane[r * row:(r + 1) * row]
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(head)
        f.write(out)
        f.write(rest)
    os.replace(tmp, path)
    return True


# ---------------------------------------------------------------- XISF (PixInsight, z. B. WBPP-Masters)
XISF_EXT = (".xisf",)
XISF_NS = "{http://www.pixinsight.com/xisf}"
XISF_TYPES = {"UInt8": "u1", "UInt16": "u2", "UInt32": "u4", "Float32": "f4", "Float64": "f8"}


def read_xisf_header(path):
    """→ (FITS-Schlüsselwörter des ersten Bilds als dict, Bildangaben). Nur Standardbibliothek. Spezifikation:
    XISF 1.0 – „XISF0100“, Länge des XML-Kopfs (4 Byte, little endian), 4 Byte frei, dann der Kopf."""
    import xml.etree.ElementTree as ET
    with open(path, "rb") as f:
        sig = f.read(16)
        if len(sig) < 16 or sig[:8] != b"XISF0100":
            raise ValueError("Keine XISF-Datei: %s" % path)
        text = f.read(struct.unpack("<I", sig[8:12])[0]).decode("utf-8", "replace")
    try:
        image = ET.fromstring(text).find(XISF_NS + "Image")
    except ET.ParseError as e:
        raise ValueError("XISF-Kopf unlesbar: %s (%s)" % (path, e)) from None
    if image is None:
        raise ValueError("XISF ohne Bild: %s" % path)
    header = {}
    for kw in image.findall(XISF_NS + "FITSKeyword"):
        name = kw.get("name", "")
        if name and name not in ("COMMENT", "HISTORY") and name not in header:
            header[name] = _fits_value(kw.get("value", ""))
    geometry = [int(v) for v in image.get("geometry", "0:0").split(":")]
    info = {"width": geometry[0], "height": geometry[1], "channels": geometry[2] if len(geometry) > 2 else 1,
            "format": image.get("sampleFormat", "Float32"), "location": image.get("location", ""),
            "compression": image.get("compression"), "storage": image.get("pixelStorage", "Planar"),
            "byteorder": image.get("byteOrder", "little"), "color": image.get("colorSpace", "Gray"),
            "checksum": image.get("checksum")}
    return header, info


def read_xisf(path):
    """→ (Daten wie read_fits: (H, W) oder (H, W, 3) als float32, Gleitkomma 0…1 → ADU; Kopf). Erste Zeile oben
    (XISF kennt nur diese Richtung). Unkomprimiert oder zlib (auch mit Byte-Shuffle) – lz4/zstd nicht."""
    header, info = read_xisf_header(path)
    where = info["location"].split(":")
    if len(where) != 3 or where[0] != "attachment":
        raise ValueError("XISF-Bild nicht als Anhang gespeichert: %s" % path)
    if info["format"] not in XISF_TYPES:
        raise ValueError("XISF-Datenformat %s nicht unterstützt" % info["format"])
    dtype = np.dtype(("<" if info["byteorder"] == "little" else ">") + XISF_TYPES[info["format"]])
    with open(path, "rb") as f:
        f.seek(int(where[1]))
        raw = f.read(int(where[2]))
    if info["compression"]:
        codec = info["compression"].split(":")[0]
        if codec not in ("zlib", "zlib+sh"):
            raise ValueError("XISF mit %s komprimiert – hier nicht lesbar (PixInsight: ohne Kompression "
                             "speichern)" % codec)
        raw = zlib.decompress(raw)
        if codec.endswith("+sh"):                    # Byte-Shuffle: erst alle ersten Bytes, dann alle zweiten …
            raw = np.frombuffer(raw, np.uint8).reshape(dtype.itemsize, -1).T.tobytes()
    w, h, c = info["width"], info["height"], info["channels"]
    arr = np.frombuffer(raw, dtype, count=w * h * c)
    arr = arr.reshape(c, h, w).transpose(1, 2, 0) if info["storage"] == "Planar" else arr.reshape(h, w, c)
    arr = arr.astype(np.float32)
    if dtype.kind == "f":
        arr *= FULL_SCALE
    return (arr[..., 0] if c == 1 else np.ascontiguousarray(arr[..., :3])), header


def read_image(path):
    """FITS oder XISF → (Daten, Kopf)."""
    return read_xisf(path) if path.lower().endswith(XISF_EXT) else read_fits(path)


def image_header(path):
    """→ (Kopf, Anzahl Farbkanäle) für FITS und XISF, ohne die Bilddaten zu lesen."""
    if path.lower().endswith(XISF_EXT):
        header, info = read_xisf_header(path)
        return header, info["channels"]
    header, _ = read_fits_header(path)
    return header, header.get("NAXIS3", 1) if header.get("NAXIS", 0) >= 3 else 1


# ---------------------------------------------------------------- Bilder laden
class Frame:
    """Ein geladenes Bild. data: CFA (H, W) bei RAW, sonst RGB (H, W, 3) – float32."""

    def __init__(self, path, data, cfa, black, white, wb, meta):
        self.path, self.data, self.cfa = path, data, cfa
        self.black, self.white, self.wb, self.meta = black, white, wb, meta


def load_raw(path):
    with rawpy.imread(path) as r:
        raw = r.raw_image_visible
        desc = r.color_desc.decode()
        names = [[desc[r.raw_pattern[y][x]] for x in range(2)] for y in range(2)]
        oy, ox = next((y, x) for y in range(2) for x in range(2) if names[y][x] == "R")
        h, w = (raw.shape[0] - oy) // 2 * 2, (raw.shape[1] - ox) // 2 * 2
        data = raw[oy:oy + h, ox:ox + w].astype(np.float32)        # RGGB
        black = float(np.mean(r.black_level_per_channel))
        white = float(r.white_level)
        wb = list(r.camera_whitebalance)
        if not wb[1] or len(set(wb[:3])) == 1:                      # nicht gesetzt → Tageslicht
            wb = list(r.daylight_whitebalance)
    g = wb[1] or 1.0
    wb = (wb[0] / g or 1.0, 1.0, wb[2] / g or 1.0)
    return Frame(path, data, True, black, white, wb, read_meta(path))


def read_bmp(path):
    with open(path, "rb") as f:
        d = f.read()
    off, = struct.unpack_from("<I", d, 10)
    w, h, _, bpp = struct.unpack_from("<iiHH", d, 18)
    if bpp not in (24, 32):
        raise ValueError("BMP mit %d Bit nicht unterstützt" % bpp)
    step = bpp // 8
    row = (w * step + 3) // 4 * 4
    rows = np.frombuffer(d, np.uint8, row * abs(h), off).reshape(abs(h), row)[:, :w * step]
    img = rows.reshape(abs(h), w, step)[..., 2::-1]                 # BGR(A) → RGB
    return img[::-1] if h > 0 else img                              # BMP steht meist auf dem Kopf


def load_jpeg(path):
    """JPEG dekodieren (macOS: sips, sonst Pillow) – ohne Drehung nach EXIF, wie die Sensordaten beim RAW. Große
    Bilder 2×2 zusammenfassen – Arbeitsgröße wie beim RAW."""
    if MACOS:
        with tempfile.TemporaryDirectory() as tmp:
            bmp = os.path.join(tmp, "bild.bmp")
            subprocess.run(["sips", "-s", "format", "bmp", path, "--out", bmp], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            data = read_bmp(bmp).astype(np.float32)
    else:
        with _pillow().open(path) as im:
            data = np.asarray(im.convert("RGB")).astype(np.float32)
    if data.shape[1] > 3000:
        data = bin2(data)
    return Frame(path, data, False, 0.0, 255.0, (1.0, 1.0, 1.0), read_meta(path))


def _pillow():
    if Image is None:
        raise ValueError("Pillow fehlt – einmalig: .venv/bin/pip install -r requirements.txt")
    return Image


def _open_raw(path):
    """RAW → Pillow-Bild: das eingebettete JPEG der Kamera, ohne eines (DNG des Simulators) entwickelt LibRaw."""
    if rawpy is None:
        raise ValueError("rawpy fehlt – einmalig: .venv/bin/pip install -r requirements.txt")
    with rawpy.imread(path) as raw:
        try:
            thumb = raw.extract_thumb()
        except (rawpy.LibRawNoThumbnailError, rawpy.LibRawUnsupportedThumbnailError):
            thumb = None
        if thumb is None or thumb.format != rawpy.ThumbFormat.JPEG:
            return Image.fromarray(raw.postprocess(half_size=True, use_camera_wb=True))      # dreht selbst
        turn = {3: Image.Transpose.ROTATE_180, 5: Image.Transpose.ROTATE_90,
                6: Image.Transpose.ROTATE_270}.get(raw.sizes.flip)
        im = Image.open(io.BytesIO(thumb.data))
        return im.transpose(turn) if turn is not None else im


def write_preview(src, dst, size, quality=None):
    """Verkleinertes JPEG (längste Seite <size>) von JPEG, PNG, TIFF oder RAW nach <dst>. → True, wenn es geklappt
    hat; ein unlesbares Bild ist kein Fehler, es gibt nur keine Vorschau. Ohne quality: Vorgabe von sips, sonst 80."""
    if MACOS:
        options = ["-s", "formatOptions", str(quality)] if quality else []
        r = subprocess.run(["sips", "-s", "format", "jpeg"] + options + ["-Z", str(size), src, "--out", dst],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        return r.returncode == 0 and os.path.isfile(dst)
    _pillow()
    unreadable = (OSError, ValueError, SyntaxError, Image.DecompressionBombError)
    if rawpy is not None:
        unreadable += (rawpy.LibRawError,)
    part = "%s.%d.teil" % (dst, threading.get_ident())              # erst fertig an seinen Platz: der Browser fragt
    try:                                                            # dieselbe Vorschau auch zweimal gleichzeitig an
        raw = kind_of(src) == "raw"
        with (_open_raw(src) if raw else Image.open(src)) as im:
            im.thumbnail((size, size))
            if not raw:                                             # RAW ist schon gedreht
                im = ImageOps.exif_transpose(im)
            if im.mode.startswith("I;16"):                          # 16 Bit grau: convert() würde abschneiden
                im = Image.fromarray((np.asarray(im) >> 8).astype(np.uint8))
            im.convert("RGB").save(part, "JPEG", quality=quality or 80)
        os.replace(part, dst)
        return True
    except unreadable:
        return False
    finally:
        if os.path.exists(part):
            os.remove(part)


def load(path):
    kind = kind_of(path)
    if kind == "raw":
        return load_raw(path)
    if kind == "jpeg":
        return load_jpeg(path)
    raise ValueError("Format nicht unterstützt: %s" % os.path.basename(path))


def bin2(a):
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    a = a[:h, :w]
    return (a[0::2, 0::2] + a[0::2, 1::2] + a[1::2, 0::2] + a[1::2, 1::2]) * 0.25


def superpixel(cfa):
    """RGGB → RGB in halber Auflösung: kein Interpolieren, schnell, rauscharm (wie „Superpixel“ bei Siril)."""
    g = (cfa[0::2, 1::2] + cfa[1::2, 0::2]) * 0.5
    return np.stack([cfa[0::2, 0::2], g, cfa[1::2, 1::2]], axis=-1)


# ---------------------------------------------------------------- PNG (zlib aus der Standardbibliothek)
def png_bytes(rgb8):
    h, w = rgb8.shape[:2]
    raw = np.zeros((h, w * 3 + 1), np.uint8)                        # Filter 0 je Zeile
    raw[:, 1:] = rgb8.reshape(h, w * 3)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw.tobytes(), 3)) + chunk(b"IEND", b""))
