# 6D Studio

Fernsteuerung für die **Canon EOS 6D** vom Mac oder Linux-PC aus – per **WLAN oder USB-Kabel**, ohne EOS Utility –, gebaut für
Nachtaufnahmen des Sternenhimmels: vom Scharfstellen über Serien und Live-Stack bis zum fertig entwickelten Bild.

**Alles Weitere steht im Handbuch: [docs/handbuch.md](docs/handbuch.md)** – Bedienung, Ablauf einer Nacht, Nachbearbeitung,
Einrichtung des zweiten Rechners, Formate, Protokoll der Kamera, Messwerte, offene Punkte und Änderungen.

- **Aufnehmen:** Livebild mit Lupe und Schärfe-Messung, Bulb mit Timer, Serien (Lights, Darks, Bias, Flats, Dark-Flats)
- **Live-Stack** mit Dark-Optimierung, Ausrichtung auch bei Bildfelddrehung und Bildanalyse
- **Kalibrieren:** Bibliothek aller Darks, Flats und Bias, zugeordnet allein nach den Daten der Bilder; geführte Aufnahme;
  Master-Bias und -Darks auf Wunsch über den zweiten Rechner mit allen Computern geteilt
- **Nachbearbeiten:** Lights prüfen und auslesen (Wolken, Tau, Unschärfe), stapeln mit PixInsight (WBPP) oder Siril, Bänder
  und Gradienten entfernen, fertig entwickeln – auf dem Mac oder auf einem Linux-PC mit Grafikkarte

```
   Browser ──HTTP :8066──┐                          ┌─ PTP/IP :15740 (WLAN) ──────────┐
                         ├──  6d-studio (Python) ───┤                                 ├── Canon EOS 6D
 gphoto2 ─ptpip:127.0.0.1┘   hält EINE Verbindung   └─ PTP über USB (ptpusb.py) ──────┘
                             offen – WLAN oder Kabel
```

## Schnellstart

Einmalig einrichten – auf dem Mac:

```bash
/opt/homebrew/bin/python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
./install.sh
```

unter Linux (Ubuntu/Debian; mehr dazu: [Linux](docs/handbuch.md#linux)):

```bash
sudo apt install python3-venv gphoto2 avahi-utils ffmpeg     # gphoto2, avahi und ffmpeg nur für einzelne Befehle
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
./install.sh
```

**Mit Kabel:** Wi-Fi an der Kamera aus, Kamera anstecken und einschalten, `6d-fernsteuerung usb`, dann:

```bash
6d-fernsteuerung studio
```

**Über WLAN:** Mac und Kamera in den iPhone-Hotspot („Maximale Kompatibilität“ an), an der Kamera Fernsteuerung (EOS Utility)
wählen, beim ersten Mal `6d-fernsteuerung wlan`, dann `6d-fernsteuerung studio`. Erstes Mal? Siehe
[Erstes Koppeln](docs/handbuch.md#erstes-koppeln).

Die Oberfläche öffnet sich unter <http://127.0.0.1:8066>. Ohne Kamera: `6d-fernsteuerung sim`
([Simulator](docs/handbuch.md#14-simulator)).

## Entwickeln

```bash
.venv/bin/python -m unittest discover -s tests      # Tests ohne Kamera
.venv/bin/ruff check studio sim tests rechner
```

Aufbau des Projekts: [Dateien des Projekts](docs/handbuch.md#dateien-des-projekts).
