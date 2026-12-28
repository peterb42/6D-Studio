# 6D Studio – Handbuch

Stand 28.12.2026. Alles über 6D Studio in einer Datei: Bedienung, Ablauf einer Nacht, Nachbearbeitung, der Rechner talos,
Technik und Messwerte. Zum Nachschlagen einer Aufgabe reichen die Kapitel 2 bis 9; ab Kapitel 10 folgen Einrichtung,
Formate, Entwicklung und das Protokoll der Kamera.

## Inhalt

- **[1. Überblick](#1-überblick)**
- **[2. Schnellstart](#2-schnellstart)**
  - [Studio starten](#studio-starten)
  - [Eine typische Nacht in Kürze](#eine-typische-nacht-in-kürze)
  - [Erstes Koppeln](#erstes-koppeln)
  - [Wenn etwas nicht geht](#wenn-etwas-nicht-geht)
- **[3. Eine Nacht planen](#3-eine-nacht-planen)**
- **[4. Aufnehmen](#4-aufnehmen)**
  - [Kopfzeile](#kopfzeile)
  - [Großes Bild umschalten](#großes-bild-umschalten)
  - [Livebild und Scharfstellen](#livebild-und-scharfstellen)
  - [Belichtung](#belichtung)
  - [Bulb-Aufnahme und Auslösen](#bulb-aufnahme-und-auslösen)
  - [Serie für Stacking](#serie-für-stacking)
  - [Namen und Ablage der Serien](#namen-und-ablage-der-serien)
  - [Letztes Foto](#letztes-foto)
  - [Protokoll](#protokoll)
  - [Tastenkürzel](#tastenkürzel)
- **[5. Live-Stack](#5-live-stack)**
  - [Live-Stack bedienen](#live-stack-bedienen)
  - [So rechnet der Live-Stack](#so-rechnet-der-live-stack)
  - [Bildanalyse](#bildanalyse)
  - [Wie andere Programme live stacken](#wie-andere-programme-live-stacken)
- **[6. Kalibrier-Bibliothek](#6-kalibrier-bibliothek)**
  - [Was zu welchen Lights passt](#was-zu-welchen-lights-passt)
  - [Optik am Lichtabfall erkennen](#optik-am-lichtabfall-erkennen)
  - [Karte und Verwaltung](#karte-und-verwaltung)
  - [Gemeinsame Bibliothek auf dem Rechner](#gemeinsame-bibliothek-auf-dem-rechner)
- **[7. Kalibrierbilder aufnehmen](#7-kalibrierbilder-aufnehmen)**
  - [Geführt aufnehmen](#geführt-aufnehmen)
  - [So entstehen die Masters](#so-entstehen-die-masters)
- **[8. Bildverwaltung](#8-bildverwaltung)**
  - [Quellen](#quellen)
  - [Ansehen und auswählen](#ansehen-und-auswählen)
  - [Aktionen der Leiste](#aktionen-der-leiste)
- **[9. Nachbearbeitung](#9-nachbearbeitung)**
  - [Schritt 1: Prüfen](#schritt-1-prüfen)
  - [Lights auslesen](#lights-auslesen)
  - [Bilder von der Karte nachladen](#bilder-von-der-karte-nachladen)
  - [Schritt 2: Stapeln](#schritt-2-stapeln)
  - [Bänder und Gradient entfernen](#bänder-und-gradient-entfernen)
  - [Schritt 3: Fertig entwickeln](#schritt-3-fertig-entwickeln)
  - [Selbst in PixInsight bearbeiten](#selbst-in-pixinsight-bearbeiten)
- **[10. Rechner (talos)](#10-rechner-talos)**
  - [Was wo läuft](#was-wo-läuft)
  - [Was passiert](#was-passiert)
  - [Rechner einrichten – im Studio](#rechner-einrichten--im-studio)
  - [Rechner einrichten – Linux-PC](#rechner-einrichten--linux-pc)
  - [Rechner aktualisieren](#rechner-aktualisieren)
  - [Datenmengen](#datenmengen)
  - [Die Grafikkarte](#die-grafikkarte)
  - [Platz und Aufräumen](#platz-und-aufräumen)
  - [Sicherheit](#sicherheit)
  - [Schnittstelle des Rechners](#schnittstelle-des-rechners)
- **[11. PixInsight, Siril und andere Programme](#11-pixinsight-siril-und-andere-programme)**
  - [Der übliche Ablauf und die Programme](#der-übliche-ablauf-und-die-programme)
  - [Was WBPP erwartet](#was-wbpp-erwartet)
  - [PixInsight ohne Oberfläche](#pixinsight-ohne-oberfläche)
  - [Was Siril erwartet](#was-siril-erwartet)
  - [Ordner für PixInsight](#ordner-für-pixinsight)
  - [Ordner für Siril](#ordner-für-siril)
  - [FITS von unten nach oben](#fits-von-unten-nach-oben)
- **[12. Kommandozeile](#12-kommandozeile)**
- **[13. Ordner und Dateien](#13-ordner-und-dateien)**
- **[14. Simulator](#14-simulator)**
  - [Simulator starten](#simulator-starten)
  - [Was der Simulator nachbildet](#was-der-simulator-nachbildet)
- **[15. Entwickeln](#15-entwickeln)**
  - [Installieren](#installieren)
  - [Linux](#linux)
  - [Tests](#tests)
  - [Dateien des Projekts](#dateien-des-projekts)
- **[16. Protokoll der EOS 6D](#16-protokoll-der-eos-6d)**
  - [Netzwerk](#netzwerk)
  - [Erkennung (Bonjour/mDNS)](#erkennung-bonjourmdns)
  - [Anmeldung und Kopplung](#anmeldung-und-kopplung)
  - [Session und Wachhalten](#session-und-wachhalten)
  - [Unterstützte Canon-Befehle](#unterstützte-canon-befehle)
  - [Eigenschaften](#eigenschaften)
  - [Ereignisse](#ereignisse)
  - [Download](#download)
  - [PTP über USB](#ptp-über-usb)
- **[17. Geprüft, Grenzen und offene Punkte](#17-geprüft-grenzen-und-offene-punkte)**
  - [Aufnahme und Live-Stack](#aufnahme-und-live-stack)
  - [Bildverwaltung und Nachbearbeitung](#bildverwaltung-und-nachbearbeitung)
  - [Rechner talos](#rechner-talos)
- **[18. Änderungen](#18-änderungen)**
- **[19. Quellen](#19-quellen)**
  - [PixInsight, Siril und Nachbearbeitung](#pixinsight-siril-und-nachbearbeitung)
  - [Live-Stacking und Kalibrierung](#live-stacking-und-kalibrierung)

## 1. Überblick

Fernsteuerung für die **Canon EOS 6D** vom Mac (oder [Linux-PC](#linux)) aus – per **WLAN oder USB-Kabel**, umschaltbar, ohne EOS Utility –,
gebaut für Nachtaufnahmen des Sternenhimmels:

- **Livebild** mit 5×/10×-Lupe der Kamera, Schärfe-Messung am Stern, Fokusantrieb
- **Bulb** Start/Stopp mit Timer, ISO/Blende/Zeit, automatischer Download
- **Serien** für Stacking (Lights, Darks, Bias, Flats, Dark-Flats) mit Siril-gerechter Ablage
- **Live-Stack** mit Ausrichtung auch bei Bildfelddrehung und **Bildanalyse** mit Empfehlungen; vorhandene Darks und Bias
  bindet er von selbst ein, passende Flats bietet er an
- **Kalibrier-Bibliothek:** Darks, Flats, Bias und Dark-Flats aller Nächte, zugeordnet allein nach den Daten der Bilder –
  beim Stapeln wie im Live-Stack; was fehlt, nimmt das Studio geführt auf. Master-Bias und -Darks lassen sich
  [über den zweiten Rechner teilen](#gemeinsame-bibliothek-auf-dem-rechner)
- **Auslese:** findet Lights mit Wolken, Tau, Dach oder Baum, unscharfen Sternen und falschem Ausschnitt, zeigt sie wie
  Blink und sortiert sie aus
- **Bildverwaltung** für Sitzungen, Einzelaufnahmen und Live-Stacks: ansehen, aussortieren, übernehmen, in installierten
  Programmen öffnen
- **Stapeln und fertig entwickeln mit PixInsight (WBPP) oder Siril** auf Knopfdruck – auch auf einem **zweiten Rechner**
  (Linux-PC mit Grafikkarte, im Heimnetz oder über Tailscale), dort mit KI-Entrauschen auf der Grafikkarte; **Bänder und
  Gradienten** (Dunst, Stadtlicht) vorher vom Himmel abziehen

```
   Browser ──HTTP :8066──┐                          ┌─ PTP/IP :15740 (WLAN) ──────────┐
                         ├──  6d-studio (Python) ───┤                                 ├── Canon EOS 6D
 gphoto2 ─ptpip:127.0.0.1┘   hält EINE Verbindung   └─ PTP über USB (ptpusb.py) ──────┘
                             offen – WLAN oder Kabel
```

Der Mac ist die Station an der Kamera. Stapeln und Fertig-Entwickeln mit PixInsight kann der Rechner **talos**
übernehmen; er bewahrt auch die gemeinsamen Masters auf: [Was wo läuft](#was-wo-läuft).

## 2. Schnellstart

### Studio starten

**Mit Kabel:** Wi-Fi an der Kamera aus (die 6D schaltet USB ab, solange Wi-Fi an ist), Kamera per USB-Kabel an den Mac,
Kamera an, dann:

```bash
6d-fernsteuerung usb
6d-fernsteuerung studio
```

**Über WLAN:**
1. iPhone: Persönlicher Hotspot an, **„Maximale Kompatibilität“** an. Mac in den Hotspot.
2. Kamera: Wi-Fi-Funktion → **Fernsteuerung (EOS Utility)**. Geht EOS Utility auf dem Mac auf → beenden.
3. Terminal: beim ersten Mal `6d-fernsteuerung wlan` (sucht die Kamera im Netz), dann `6d-fernsteuerung studio`.

Die Oberfläche öffnet sich unter <http://127.0.0.1:8066> – immer mit dem **Kamerabild**, zum Einrichten. Weitere Befehle:
`6d-fernsteuerung` ohne Argument (siehe [Kommandozeile](#12-kommandozeile)). Erstes Mal? Siehe
[Erstes Koppeln](#erstes-koppeln) und [Installieren](#installieren) (venv für Live-Stack und Bibliothek).

### Eine typische Nacht in Kürze

1. Livebild an → Stern anklicken, Doppelklick (Lupe 10×), scharfstellen → Objektiv auf MF.
2. Live-Stack starten → Light-Serie starten → **das erste Light ansehen: Sind die Sterne rund?** Striche heißen, die
   Nachführung läuft nicht, und solche Lights lassen sich nicht stapeln. Danach zwischendurch auf „Live-Stack“ schauen,
   Bildanalyse lesen. Vorhandene Darks sind gleich dabei; bietet er Flats an, genügt **Flats verwenden**.
3. Direkt danach Darks über „Geführt aufnehmen …“ (gleiche Temperatur; entfällt, wenn die
   [Kalibrier-Bibliothek](#6-kalibrier-bibliothek) schon passende hat).
4. Vor dem Abbauen Flats (Fokus und Blende nicht anfassen). Bias gern später zu Hause.
5. Am nächsten Tag in **Bilder**: Lights prüfen und auslesen, stapeln, fertig entwickeln – auf dem Mac mit PixInsight
   oder Siril, oder mit PixInsight auf dem [Rechner](#was-wo-läuft).

Wie viele Bilder, welche Einstellungen: [Kapitel 3](#3-eine-nacht-planen). Nachbearbeitung: [Kapitel 9](#9-nachbearbeitung).

### Erstes Koppeln

Nur für WLAN, und nur nötig, wenn `~/.gphoto/settings` keine `ptp2_ip=guid=`-Zeile hat oder die Kamera zurückgesetzt
wurde:

1. GUID erzeugen und eintragen (gphoto2-Format, 16 Bytes mit Doppelpunkten).
2. Kamera: Fernsteuerung (EOS Utility) → „Kopplung starten“.
3. `tools/ptpip-handshake.py 172.20.10.3` – wartet bis 90 s; fragt die Kamera nach, mit OK bestätigen.

### Wenn etwas nicht geht

| Problem | Abhilfe |
|---|---|
| Kamera am Kabel nicht gefunden | Wi-Fi an der Kamera ausschalten – sonst meldet sich die 6D nicht am USB. Den macOS-Dienst `ptpcamerad` beendet das Studio selbst, unter Linux hängt es die Kamera in der Dateiverwaltung aus. `6d-fernsteuerung status` zeigt Verbindungsart, Studio und Anmeldung. |
| Kamera im WLAN nicht gefunden | Hotspot mit „Maximale Kompatibilität“ (die 6D kann nur 2,4 GHz)? An der Kamera die Fernsteuerung neu starten, dann `6d-fernsteuerung wlan`. EOS Utility und seinen Helfer in der Menüleiste beenden. |
| Nach „Studio beenden“ keine Verbindung über WLAN | Normal: Die 6D beendet die Fernsteuerung beim Trennen. An der Kamera neu starten. |
| Kamera löst nachts nicht aus | Objektivschalter auf MF – auf AF versucht die 6D bei jeder Auslösung scharfzustellen. |
| Änderung am Studio nicht zu sehen, oder oben steht „Das Studio läuft noch mit der vorigen Fassung“ | Oberfläche: Browser neu laden (Cmd+R). Server: `6d-fernsteuerung stop`, dann `studio`. |
| Live-Stack nach einem Neustart weg | Die Lights liegen auf dem Mac: **Nachstacken**. |
| „In allen Lights sind die Sterne Striche“ oder „ließen sich nicht aneinander ausrichten“ | Die Nachführung lief nicht mit (oder: unscharf, bewölkt). Retten lässt sich das nicht – Bilder ansehen mit [Lights auslesen](#lights-auslesen). Die Kalibrierbilder der Sitzung bleiben brauchbar, also nicht löschen. |
| Entrauschen auf talos dauert 6 Minuten statt 19 s | Ein anderes Programm belegt den Grafikspeicher, z. B. der Sprachmodell-Server: [Die Grafikkarte](#die-grafikkarte). |
| „Rechner nicht erreichbar“ in der Karte „Kalibrier-Bibliothek“ | talos ist aus, oder dieser Computer ist nicht im Heimnetz (Tailscale fehlt noch). Der Live-Stack läuft weiter, mit den Masters, die hier liegen. |
| „Der Dienst auf dem Rechner ist noch die vorige Fassung“ | Auf talos die neue Fassung holen und den Dienst neu starten: [Rechner aktualisieren](#rechner-aktualisieren). |
| `bind [::1]:5905: Address already in use` beim SSH-Tunnel | Der Tunnel läuft schon. `open vnc://localhost:5905` genügt: [Auf talos in PixInsight bearbeiten](#auf-talos-in-pixinsight-bearbeiten). |

## 3. Eine Nacht planen

Empfohlener Ablauf für die EOS 6D auf dem Stativ, ungekühlt.

**Kalibrierbilder:** **Darks** enthalten das Wärmerauschen und hängen von ISO, Zeit und **Temperatur** ab. **Bias**
enthalten das Ausleserauschen (ISO, kürzeste Zeit). **Flats** enthalten Vignettierung und Staub; sie gehören zu Optik,
Blende und Fokus. **Dark-Flats** sind Darks mit der Zeit der Flats.

| Wann | Was | Wie viele | Hinweise |
|---|---|---|---|
| Zu Hause, beliebig | **Bias** | 40–50 | Modus M, Studio stellt 1/4000, gleiche ISO wie später. Einmal machen, wiederverwenden (Bias ändern sich kaum). |
| Vor Ort | Scharfstellen | – | Livebild, heller Stern, Lupe 10×, Stern-Ø minimieren. Tipp: kurz Modus M, 30 s, hohe ISO → helleres Livebild. |
| Nacht | **Lights** | so viele wie möglich | Modus B oder M. Belichtungszeit nach NPF-/500er-Regel (ohne Nachführung), z. B. 24 mm ≈ 10–15 s. |
| Direkt nach den Lights | **Darks** | 15–30 | **Gleiche ISO und Zeit**, Deckel drauf, Sucher abdecken. Gleich anschließend, damit die Temperatur passt. |
| Vor dem Abbauen | **Flats** | 20–30 | Modus Av, **Fokus und Blende nicht anfassen**. Weißes T-Shirt + Tablet/Dämmerung, Histogramm etwa mittig. ISO 100–400. |
| Optional | **Dark-Flats** | 20–30 | Modus M, Zeit der Flats. Bei kurzen Flats reichen meist die Bias. |

**Was sich wiederverwenden lässt:**
- **Bias** je benutzter ISO einmal zu Hause, hält lange.
- **Darks** am Ende jeder Nacht mit der Zeit der Lights. Über die Zeit wächst so eine Bibliothek über viele Temperaturen,
  aus der die Auswahl für spätere Nächte das passende Dark nimmt; die Dark-Optimierung gleicht den Rest aus.
- **Flats in jeder Nacht:** Staub wandert, und schon ein anderer Fokus ändert die Vignettierung. Einmal je Optik genügt –
  sie gelten für alle Objekte der Nacht.
- **Dark-Flats** nur bei Flat-Zeiten ab etwa 1 s.

**Temperatur bei DSLRs:** Das Wärmesignal verdoppelt sich grob alle ~6 °C. Die 6D schreibt eine Gehäusetemperatur
(`CameraTemperature`) in die EXIF-Daten. Für eine **Dark-Bibliothek** sortiert man Darks nach ISO, Zeit und Temperatur
(±2–3 °C) und nimmt passende Darks zu den Lights – das übernimmt die [Kalibrier-Bibliothek](#6-kalibrier-bibliothek).
Siril bietet für DSLRs außerdem **Dark-Optimierung** an, die das Master-Dark an das Rauschen der Lights anpasst. Das hilft,
wenn die Temperatur nicht genau passt; der [Live-Stack](#5-live-stack) macht es genauso.

**Ausarbeitung:** am einfachsten im Studio ([Nachbearbeitung](#9-nachbearbeitung)). Von Hand in Siril: im Sitzungsordner das
Skript `OSC_Preprocessing`; bei langen Serien vom Stativ Registrierung mit **Rotation** (Bildfelddrehung).

## 4. Aufnehmen

Die Oberfläche hat drei Bereiche: die **Kopfzeile**, links das **große Bild** (Kamera, Live-Stack oder Bilder) mit seinen
Werkzeugen, rechts die **Karten** (Belichtung, Bulb, Serie, Live-Stack, Bibliothek, Letztes Foto, Protokoll).
Einstellungen wie Serienfelder, Nachtmodus, Fadenkreuz und Live-Stack-Optionen merkt sich der Browser.

### Kopfzeile

| Element | Funktion |
|---|---|
| Verbindung | Grün mit Kameraname und „WLAN 172.20.10.3“ bzw. „USB-Kabel“, wenn die 6D angemeldet ist; sonst, was gerade passiert (Anmeldung über WLAN dauert ~4 s). |
| **WLAN \| Kabel** | Verbindungsart umschalten: Das Studio trennt und verbindet gleich neu (nicht während einer Belichtung oder Serie). Ein Klick auf „WLAN“, wenn WLAN schon gewählt ist, fragt nach einer anderen IP-Adresse. Die Wahl gilt auch für `6d-fernsteuerung` (`~/.gphoto/6d-verbindung`). Am Kabel: an der Kamera Wi-Fi aus. |
| Modus | Stellung des Moduswahlrads (M, B, Av …) – wichtig für Bulb, Serien und den Assistenten. |
| Fotos: … | Zielordner auf dem Mac. |
| **Nachtmodus** (<kbd>N</kbd>) | Alles in Rot – schont die Dunkelanpassung der Augen. |

### Großes Bild umschalten

**Anzeige: Kamera | Live-Stack | Bilder** schaltet, was das große Bild zeigt (<kbd>V</kbd> Kamera ↔ Live-Stack,
<kbd>B</kbd> Bilder). Beim Öffnen ist es immer die Kamera; zum Live-Stack wechselt die Anzeige **nur** per Klick
oder <kbd>V</kbd> – auch nicht beim Starten des Live-Stacks. Läuft ein Stapel, zeigt der Knopf die Bildanzahl
(„Live-Stack · 12“). **Bilder** ist die [Bildverwaltung](#8-bildverwaltung).

### Livebild und Scharfstellen

| Element | Funktion |
|---|---|
| **Livebild** (<kbd>L</kbd>) | Livebild der Kamera ein/aus (mit Bildrate). Während einer Bulb-Belichtung pausiert es. |
| **Lupe 1× / 5× / 10×** (<kbd>1</kbd> <kbd>5</kbd> <kbd>0</kbd>) | Die Vergrößerung der Kamera selbst – echte Sensordetails, nicht hochgerechnet. |
| **Ausschnitt** ◀ ▲ ▼ ▶ (Pfeiltasten), **Mitte** | Verschiebt den vergrößerten Ausschnitt um ¼ seiner Breite; „Mitte“ zentriert und löscht das Ziel. |
| **Fadenkreuz** | Blendet ein Fadenkreuz ein – zum Ausrichten und Einrahmen. |
| Klick ins Bild (1×) | Setzt das **Ziel** (gelber gestrichelter Kreis), z. B. einen hellen Stern. |
| Doppelklick | Lupe 10× an dieser Stelle; in der Lupe zurück auf 1×. |
| **Grünes Quadrat** | Der Stern, an dem gemessen wird. Mit Ziel: der hellste Stern in dessen Nähe, und es bleibt bei ihm, solange er ähnlich hell ist. Ohne Ziel: der hellste Stern im ganzen Bild – springt bei ähnlich hellen Sternen. |
| **Stern-Ø** | Durchmesser des gemessenen Sterns bei halber Helligkeit in Pixeln – je kleiner, desto schärfer. Daneben der Bestwert („best“), „überbelichtet“ bei gesättigtem Stern, und ein Verlauf (tiefer = schärfer). ↺ setzt Verlauf und Bestwert zurück. |
| **Fokus** ⟪ ‹‹ ‹ · › ›› ⟫ (<kbd>,</kbd> <kbd>.</kbd> fein) | Fokusmotor des Objektivs, nah/fern in drei Schrittgrößen. Nur mit Livebild und **Objektivschalter auf AF**; bei MF lehnt die Kamera ab. Das Studio stellt nicht selbst scharf. |
| **Anzeige hell**, **Kontrast** | Nur für die Anzeige (dunkle Sterne sichtbar machen), ändert nichts am Foto. |

**So wird scharfgestellt:** Livebild an → hellen Stern anklicken → Doppelklick (10×) → mit ‹ › oder am Fokusring
drehen, bis Stern-Ø am kleinsten ist → **vor der Serie Objektiv auf MF** (verstellt den Fokus nicht; auf AF
versucht die 6D bei jeder Auslösung scharfzustellen und löst nachts oft nicht aus).

### Belichtung

**ISO**, **Blende**, **Zeit**: Auswahl genau der Werte, die die Kamera gerade anbietet; Änderungen gehen sofort an
die Kamera, Änderungen an der Kamera erscheinen hier. Im Modus B bestimmt Start/Stopp die Zeit. Meldet das Objektiv
keine Blende (manuelles Objektiv), wird sie am Objektiv eingestellt.

### Bulb-Aufnahme und Auslösen

- **Start/Stopp** (Moduswahlrad auf **B**): Langzeitbelichtung mit laufender Uhr und Fortschrittsbalken.
- **Auto-Stopp nach** min/s oder per Vorwahl (manuell, 15 s … 8 min): Das Studio beendet die Belichtung selbst;
  „manuell“ belichtet bis Stopp.
- **Auslösen**: ein Bild mit der Zeit der Kamera (nicht im Modus B).
- Während einer Serie sind beide gesperrt.

### Serie für Stacking

Nimmt eine Folge gleichartiger Bilder auf und legt sie Siril-gerecht ab (Karte **„Serie für Stacking“**; API:
`POST /api/series/start`, `/api/series/stop`).

| Feld | Funktion |
|---|---|
| **Bildtyp** | Light, Dark, Bias, Flat, Dark-Flat – mit Hinweis, wie die Kamera stehen muss (Tabelle unten). |
| **Objekt** | Name für Ordner und Dateien, z. B. „Milchstraße“. |
| **Anzahl** | 1–999 Bilder. |
| **Belichtung** | Nur im Modus B (Lights, Darks); im Modus M gilt die Zeit der Kamera, sie wird angezeigt. |
| **Pause** | Wartezeit zwischen den Bildern (0–600 s). |
| **Auf den Mac** | alles · nur RAW · nur JPEG · nichts (bleibt auf der Karte; die RAWs lassen sich vor dem Stapeln [nachladen](#bilder-von-der-karte-nachladen)). Bei RAW+JPEG spart „nur RAW“ für den Live-Stack die halbe Wartezeit; „nur JPEG“ ist am schnellsten, dann aber ohne Kalibrierung. |
| **Serie starten** / **Nach diesem Bild stoppen** | Zweiter Klick auf Stopp: sofort (eine laufende Bulb-Belichtung wird beendet und gespeichert). |

| Bildtyp | Moduswahlrad | Zeit | Download-Vorgabe |
|---|---|---|---|
| **Light** | B (Zeit im Studio) oder M (Zeit der Kamera) | wie eingestellt | alles |
| **Dark** | wie die Lights, Deckel drauf, Sucher abdecken | wie die Lights | nur RAW |
| **Bias** | M | Studio stellt die **kürzeste Zeit** (1/4000) ein | nur RAW |
| **Flat** | Av | Kamera bestimmt die Zeit; Fokus und Blende wie bei den Lights. Das Studio misst die Helligkeit jedes Flats und meldet beim ersten „gut“ oder „zu dunkel: +1…+2 EV“ (ideal 30–60 %). | nur RAW |
| **Dark-Flat** | M, Deckel drauf | Studio stellt ISO und Zeit der letzten Flats ein | nur RAW |

- Zwischen den Bildern wartet die Serie, bis die Kamera das Bild gemeldet hat (`ObjectAddedEx`), plus die **Pause**. So
  werden RAW und JPEG sicher dem richtigen Bild zugeordnet.
- Während einer Serie sind der Bulb-Knopf und „Auslösen“ gesperrt.
- Downloads laufen **in Stücken** (`GetPartialObject`, 256 KB), und Bulb-Befehle haben **Vorrang**: Ein laufender Download
  verzögert das Ende einer Belichtung um höchstens ~0,25 s statt um bis zu 20 s. Kann die Kamera kein `GetPartialObject`,
  wird am Stück geladen. Geprüft an der echten 6D am Kabel.
- Lights merkt sich das Studio (ISO, Zeit, Sensortemperatur) – für den Dark-Assistenten und die Bibliothek. Läuft ein
  Live-Stack, kommt jedes geladene Light hinein.
- Kalibrierbilder gehören mit dem Laden zur [Bibliothek](#6-kalibrier-bibliothek), und ab 3 RAWs entsteht gleich ihr Master.
  Was auf der Karte bleibt, fehlt ihr, bis es [nachgeladen](#bilder-von-der-karte-nachladen) ist.

### Namen und Ablage der Serien

```
~/Pictures/6D-Tethering/Astro/
  2026-11-18_Milchstrasse/                 ← <Nacht>_<Objekt>
    lights/     LIGHT_Milchstrasse_20261118-231405_ISO3200_30s_f2.8_0001.CR2
                LIGHT_Milchstrasse_20261118-231405_ISO3200_30s_f2.8_0001.JPG   (bei RAW+JPEG)
    darks/      DARK_Milchstrasse_20261119-004512_ISO3200_30s_f2.8_0001.CR2
    biases/     BIAS_Milchstrasse_…_ISO3200_1-4000s_f2.8_0001.CR2
    flats/      FLAT_Milchstrasse_…_ISO200_1-60s_f2.8_0001.CR2
    darkflats/  DARKFLAT_…
    serie.csv   eine Zeile pro Datei
```

- **Ordnernamen `lights/darks/biases/flats`** sind genau das, was die Siril-Skripte erwarten (z. B. `OSC_Preprocessing`).
  Siril im Sitzungsordner starten, Skript wählen, fertig.
- **Nacht** = Datum 12 Stunden vor der Aufnahme (wie `$$DATEMINUS12$$` bei N.I.N.A.). Sie wechselt also mittags; Bilder
  nach Mitternacht landen im Ordner des Abends.
- **Dateiname:** Typ, Objekt, Startzeit, ISO, Belichtung (`30s`, `2.5s`, `1-4000s`), Blende (`f2.8`, `f--` bei manuellen
  Objektiven), laufende Nummer. Programme sortieren die Dateien dadurch richtig, und die wichtigen Werte stehen auch ohne
  EXIF im Namen.
- **Nummern** laufen im Ordner fort – auch wenn eine neue Serie startet, während noch Bilder der vorigen geladen werden.
  Eine zweite Serie überschreibt also nichts.
- **`serie.csv`** enthält jede Datei, auch die, die nur auf der Karte liegt (dann mit dem **Kamera-Dateinamen**, z. B.
  `IMG_1234.CR2`). Vor dem Stapeln holt **Bilder → Von der Kamera laden** diese RAWs nach
  ([mehr dazu](#bilder-von-der-karte-nachladen)). Spalten: `typ, nr, datei, kameradatei, ordner, start,
  belichtung_geplant_s, belichtung_ist_s, iso, blende, zeit, modus, geladen`. `belichtung_ist_s` ist die gemessene
  Bulb-Zeit. `geladen`: `ja`, `nein (auf der Karte)`, `nein (nicht auf der Karte gefunden)` oder `übernommen`
  (Einzelaufnahme, die in die Sitzung verschoben wurde).

### Letztes Foto

Vorschau des zuletzt geladenen Fotos (Klick: groß), Größe und Zeit, darunter die vorigen 8 und der Fortschritt
laufender Downloads. **Fotos nach der Aufnahme automatisch auf den Mac laden** gilt für Einzelbilder und Bulb;
Serien haben ihre eigene Einstellung.

### Protokoll

Alle Ereignisse (Verbindung, Aufnahmen, Downloads, Live-Stack, Masters, Fehler) – auch in
`~/.gphoto/6d-proxy.log`.

### Tastenkürzel

| Taste | Funktion |
|---|---|
| <kbd>L</kbd> | Livebild ein/aus |
| <kbd>1</kbd> <kbd>5</kbd> <kbd>0</kbd> | Lupe 1×, 5×, 10× |
| Pfeiltasten | Ausschnitt der Lupe verschieben |
| <kbd>,</kbd> <kbd>.</kbd> | Fokus fein nah / fern |
| <kbd>V</kbd> | Anzeige Kamera ↔ Live-Stack |
| <kbd>B</kbd> | Anzeige Bilder (Bildverwaltung) ↔ Kamera; <kbd>Esc</kbd> schließt die große Ansicht |
| <kbd>N</kbd> | Nachtmodus |

In der Ansicht „Lights auslesen“ gelten [eigene Tasten](#lights-auslesen).

## 5. Live-Stack

Stapelt jedes Light, das auf den Mac kommt (Serie oder einzelne Aufnahme), sofort zu einem rauschärmeren Bild. Eigene
Pipeline mit numpy und rawpy (`studio/livestack.py`), angelehnt an **OpenLiveStacker** (Ablauf, „Satelliten entfernen“,
Streckung nur für die Anzeige) und **Siril** (Dark-Optimierung, kosmetische Korrektur, Ausrichtung mit Drehung). Siril selbst
wird nicht gebraucht – aber alle Ergebnisse sind FITS, die Siril direkt liest. Braucht die venv
([Installieren](#installieren)).

### Live-Stack bedienen

Karte „Live-Stack“ → **Live-Stack starten**, dann die Lights aufnehmen. „Anzeige: Live-Stack“ (<kbd>V</kbd>) zeigt das
Ergebnis. Um Darks und Bias braucht man sich nicht zu kümmern:

- **Darks und Bias** wählt das Studio beim ersten RAW aus allen Sitzungen, nach ISO, Zeit und Temperatur
  ([Regeln](#was-zu-welchen-lights-passt)). Hat ein Light später eine andere ISO oder Zeit, wählt es dafür neu.
- **Flats** sucht es nach dem 1., 3. und 10. Light und **bietet passende an**, das beste zuerst, mit der Begründung (z. B.
  „Lichtabfall wie bei den Lights, Rest 3 %“). **Flats verwenden** stapelt alle bisherigen Lights damit neu (~1,4 s je
  Light), neue gehen im selben Stapel weiter. **Ohne Flats weiter** schließt das Angebot. Von selbst nimmt es Flats nicht:
  Ob seither Staub gewandert ist oder die Kamera gedreht wurde, sieht man den Bildern nicht an.
- **Kommt etwas später dazu** – Darks oder Flats aus einer Serie oder von der Karte –, bietet der laufende Stapel es ebenso an.
- **Liegen auf dem Rechner bessere Darks oder Bias** ([gemeinsame Bibliothek](#gemeinsame-bibliothek-auf-dem-rechner)), fragt
  das Studio: **Holen und verwenden** kopiert sie her und stapelt neu, **Nicht holen** lässt alles, wie es ist.
- **Auch nach dem Ende** lässt sich ein Angebot annehmen: Das Studio stapelt neu und speichert ein zweites Ergebnis.
- **Fehlt ein Master**, baut das Studio ihn zuerst, etwa 0,6 s je Bild, solange warten die Lights (30 Flats mit 25 Dark-Flats:
  36 s auf dem M1).

| Element | Funktion |
|---|---|
| **Bias**, **Darks** | Automatisch (Vorgabe), Keine, oder ein bestimmter Satz der [Bibliothek](#6-kalibrier-bibliothek). |
| **Flats** | Passende anbieten (Vorgabe), Passende gleich nehmen, Keine, oder ein bestimmter Satz. Gleichen Vignettierung und Staubschatten aus. |
| … im laufenden Stapel | Die drei Felder zeigen, was er benutzt. Eine andere Wahl stapelt nach Rückfrage alle Lights neu. Ein von Hand gewählter Satz gilt nur für diesen Stapel, der nächste beginnt wieder mit der Vorgabe. |
| **Dark-Optimierung** | Skaliert das Wärmesignal des Darks mit dem Faktor k (0–4), der das Rauschen am kleinsten macht – gleicht Temperatur- und Zeitunterschiede aus (Siril `-opt`). |
| **Hotpixel-Filter je Bild** | Entfernt einzelne helle Pixel, die die Hotpixel-Karte nicht kennt, und Treffer kosmischer Strahlung. |
| **Satelliten und Flugzeuge entfernen** | Verwirft je Pixel den hellsten Wert (ab 3 Bildern). |
| **Live-Stack starten** / **Beenden & speichern** / **Neu beginnen** | Neu beginnen leert den Stapel; das nächste Bild wird die neue Referenz. |
| Statuszeile | Bilder, Gesamtbelichtung, verworfene Bilder, RAW/JPEG; was gerade gerechnet wird. |
| Kalibrierzeilen | Je eine für Bias, Darks und Flats: welcher Satz, warum er passt oder was fehlt; Anzahl Hotpixel, aktuelles k. |
| Tabelle | Die letzten 8 Bilder: Sterne (zugeordnet/gefunden), k, FWHM, Drehung, Restfehler der Ausrichtung (±px); verworfene mit Grund. |
| **Nachstacken** | Stapelt die Lights einer vorhandenen Sitzung – auch ohne Kamera. Läuft noch der Stapel einer anderen Sitzung, fragt das Studio: **Speichern und neu beginnen** oder **Dazu stapeln** (gleiche Himmelsgegend und Optik, etwa zwei Serien vom selben Objekt). Lights, die schon im Stapel sind, zählen nicht doppelt. |

**Unter dem Bild:**

| Element | Funktion |
|---|---|
| **Helligkeit**, **Schwarzpunkt**, **Auto** | Automatische Streckung wie Siril (Hintergrund auf 25 %, Schwarzpunkt Median − 2,8 · MAD); Auto stellt die Vorgabe wieder her. |
| **Hintergrund ebnen** (Vorgabe: an) | Gleicht Gradient (Horizont, Lichtverschmutzung) und Vignettierung für die Anzeige aus – sonst schneidet die Streckung dunkle Ecken schwarz ab. Helle Bereiche (Milchstraße, Lampen) bleiben erhalten. |
| **Speichern**, **Öffnen** | Speichert den Stapel jetzt (FITS + PNG) bzw. öffnet das zuletzt gespeicherte PNG. |

Alle Regler wirken nur auf Anzeige und PNG – das FITS bleibt linear.

**Ergebnis:** `Astro/<Nacht>_<Objekt>/livestack/LIVESTACK_<Zeit>_<n>x<Zeit>_raw.fits` (linear, 32 Bit, liest Siril direkt)
und `.png` (gestreckt, wie angezeigt). Gespeichert wird bei „Beenden & speichern“ und „Speichern“.

### So rechnet der Live-Stack

Je Bild (RAW):

| Schritt | Wie | Vorbild |
|---|---|---|
| 1. Bias abziehen | Master-Bias gleicher ISO, sonst Schwarzwert der Kamera (2047) | Siril „=2048“ |
| 2. Dark abziehen | Wärmesignal = Master-Dark − Bias, mal **k**. Dark-Optimierung: k ∈ [0, 4] per Goldener-Schnitt-Suche (Toleranz 0,001), kleinste Streuung im 512×512-Feld der Bildmitte, je Farbe des Bayer-Musters – **ohne die Pixel der Hotpixel-Karte** (Schritt 4 ersetzt sie ohnehin) | Siril `-opt` |
| 3. Flat teilen | durch den Master-Flat, **je Farbkanal des Bayer-Musters auf 1 normiert** (Median der Bildmitte) – gleicht Vignettierung und Staubschatten aus, ohne die Farben zu verschieben, auch wenn die Lichtquelle farbig war; Werte unter 0,05 (tote Ecken) werden nicht geteilt | Siril `-flat`, `-equalize_cfa` |
| 4. Hotpixel | aus dem Wärmesignal (Median + 5σ, höchstens 1 %), ersetzt durch die 4 gleichfarbigen Nachbarn; dazu ein Filter je Bild für Reste und kosmische Strahlung (Sterne bleiben, weil ihr Licht mehrere Pixel trifft) | Siril „cosmetic correction“ |
| 5. Debayer | Superpixel (halbe Auflösung, 6D: 2748 × 1835) | Siril „Superpixel“ |
| 6. Ausrichten | bis 100 Sterne (Blockhintergrund, 5σ, Schwerpunkt), Dreiecke aus je 5 Nachbarn, log. Seitenverhältnisse vergleichen → grobe Ähnlichkeit (Verschiebung + Drehung); dann **Homographie** über alle Sterne, Toleranz schrittweise 16 → 2 px | astroalign, Siril `-transf=homography` |
| 7. Mitteln | bilinear auf das erste Bild verzerren, laufender Mittelwert mit Abdeckung je Pixel; optional hellsten Wert je Pixel verwerfen | OpenLiveStacker „Remove Satellites“ |
| 8. Anzeige | **Hintergrund ebnen** (Ebene + radiale Vignettierung, an Block-Mediane angepasst, helle Bereiche ausgespart), Weißabgleich der Kamera, Midtones Transfer Function je Farbe (Schatten: Median − 2,8 · MAD, Hintergrund auf 25 %) | Siril/PixInsight Autostretch, Siril Hintergrundextraktion |
| 9. Bildanalyse | alle 10 Bilder, am Ende und per „Bild prüfen“ – siehe [Bildanalyse](#bildanalyse) | – |

JPEGs werden nur ausgerichtet und gemittelt (sie sind nicht linear, also keine Kalibrierung). Bilder mit weniger als 6
zugeordneten Sternen werden verworfen (Wolken, Verwackeln) und in der Liste mit Grund angezeigt.

**Warum Homographie:** Auf dem Stativ dreht sich der Himmel um die Kamera. Ein (verzeichnungsfreies) Objektiv bildet eine
solche Drehung exakt als projektive Abbildung ab (Bild = K·R·K⁻¹), nicht als Drehen + Verschieben. Bei Teleobjektiven ist
der Unterschied winzig, bei Weitwinkel groß: gemessen an der 6D mit 24 mm nach 0,7° Bildfelddrehung lagen Sterne am Rand mit
Drehen + Verschieben **7 px** daneben (Doppelsterne zum Rand hin), mit Homographie **0,2 px**.

**Warum Hintergrund ebnen:** Die automatische Streckung setzt den Schwarzpunkt knapp unter den Median des Himmels. Was
dunkler ist – Ecken mit Vignettierung, die Seite gegenüber der Lichtverschmutzung – wird schwarz abgeschnitten, umso mehr, je
rauschärmer der Stapel wird. Gemessen: Ecken 15 % dunkler bei f/4. Das Ebnen wirkt nur auf die Anzeige und das PNG; im FITS
bleibt alles linear, dort korrigieren Flats die Vignettierung.

**Dark-Optimierung verstehen:** k ist der Faktor mit dem kleinsten Gesamtrauschen – nicht das reine Temperaturverhältnis.
Sind die Darks gut (viele, lange Zeit), liegt k nahe am Verhältnis des Wärmesignals (z. B. 0,5 bei 6 °C kälteren Lights). Bei
wenigen, kurzen Darks bringt der Master eigenes Rauschen mit, dann ist k kleiner – das ist Absicht. k steht je Bild in der
Liste. Die Hotpixel bleiben bei der Suche außen vor: An der echten 6D (3 s, Darks 27 °C, Lights 35–40 °C) trieben sie k an
den alten Anschlag 2, ohne sie ergab sich 0,55 – bei gleichem Rauschen im Stapel, denn die Hotpixel ersetzt ohnehin die
Hotpixel-Karte.

**Gemessen** (MacBook M1): Ein 6D-RAW braucht ~1,4 s (Laden 0,3 s, Hotpixel 0,14 s, Sterne 0,1 s, Verzerren 0,5 s, Anzeige
0,2 s), die Bildanalyse ~1 s alle 10 Bilder – wenig gegen ~25 s Download über den Hotspot. Der Kamera-Thread wird dabei
höchstens 7 ms aufgehalten (Bulb-Stopp bleibt pünktlich). Restfehler der Ausrichtung an der echten 6D: 0,22 px im Median.

**Grenzen:** Mittelwert ohne Ausreißerverwerfung (außer „Satelliten“) – für das Endbild die RAWs mit PixInsight oder Siril
stapeln. Der Vordergrund verschmiert, weil auf die Sterne ausgerichtet wird.

### Bildanalyse

Prüft den Stapel und die Kalibrierung alle 10 Bilder, am Ende und per **Bild prüfen** (`studio/analysis.py`). Jeder Befund
nennt Messwert und Empfehlung: ✓ in Ordnung · i Hinweis · ! Verbesserung möglich.

| Prüfung | Gemessen | Empfehlung, z. B. |
|---|---|---|
| Bias | Master vorhanden? Anzahl Bilder | 30–50 Bias bei der ISO der Lights |
| Dark – Temperatur | Darks gegen Lights (Sensortemperatur aus der CR2), ab 5 °C Unterschied | Darks direkt nach den Lights – die 6D heizt sich im Livebild um 10 °C auf |
| Dark – Faktor | k am Anschlag (0 oder 4)? | Darks passen nicht, neu aufnehmen |
| Dark – Wärmesignal | Wärmesignal im Light gegen das Rauschen | bei kurzer Belichtung wirkt der Dark v. a. als Hotpixel-Karte, die Anzahl zählt |
| Dark – Rauschgrenze | Rauschen des Masters × k gegen Einzelbild: ab N ≈ (σ_Bild / (k·σ_Master))² Bildern begrenzt der Master den Stapel | mehr Darks – die Grenze wächst mit ihrer Anzahl |
| Rauschgewinn | Rauschen im Stapel gegen Einzelbild/√N (je Bild nach dem Verzerren gemessen) | festes Muster („Walking Noise“): passende Kalibrierung, Dithering |
| Hintergrund | Vignettierung (Ecken gegen Mitte), Gradient, helle Bereiche je Neuntel, Überbelichtung | Flats; Lichtquelle oder Wolke |
| Flat | was mit Master-Flat an Vignettierung übrig bleibt (ab ±5 %), Helligkeit der Flats | Ecken noch dunkler: Blende, Fokus oder Brennweite anders als bei den Lights; Ecken heller (Überkorrektur): Offset fehlt → Bias oder Dark-Flats, Master-Flat neu; Flats unter 20 %: Belichtungskorrektur +1…+2 EV |
| Sterne | Breite (FWHM) und Form in Mitte und Rand, Stapel gegen Einzelbild, Restfehler der Ausrichtung | Abblenden (Koma), Stativ, Wind |
| Bilder | verworfene, Wolken und Streulicht (Hintergrund +20 % oder −40 % Sterne), Temperaturverlauf; ab 3 verworfenen Bildern mit je 30+ Sternen: anderer Bildausschnitt | Bilder aussortieren; nach neuem Ausrichten „Neu beginnen“ |

Ergebnis an der echten 6D (50 × 3 s, ISO 800, f/4): Darks 9 °C kälter (bei 3 s unkritisch), Master-Dark begrenzt ab ~56
Bildern (mit 50 statt 20 Darks ab ~140), Ecken 15 % dunkler, Rauschen sinkt wie √N, Sterne bis in die Ecken rund.

### Wie andere Programme live stacken

| Programm | Kameras | Kalibrierung live | Ausrichtung | Bemerkung |
|---|---|---|---|---|
| **SharpCap** (Windows) | Astrokameras, eingeschränkt DSLR | Dark und Flat pro Bild vor dem Ausrichten, rohe Bilder werden unkalibriert gespeichert | Mehrstern-Ausrichtung, mind. 3 (besser 10+) Sterne; Phasenkorrelation für Planeten | Vorbild für den Ablauf: kalibrieren → ausrichten → aufaddieren |
| **ASIAIR** (ZWO) | ZWO, DSLRs | Master-Dark/Flat/Bias als FITS, empfohlen: **Dark-Bibliothek** vorab | Sterne | Bias für DSLRs ausdrücklich wichtig; bekannte Farbprobleme bei Dark-Abzug live |
| **Siril** `livestack` | FITS und **Kamera-RAW** | `start_ls -dark=… -flat=…`, Master vorher erstellen | nur Verschiebung, `-rotate` für Bildfelddrehung | Überwacht einen Ordner oder bekommt Dateien per Befehl; während der Session keine anderen Befehle |
| **ALS – Astro Live Stacker** | FITS und DSLR-RAW | Darks | Sterne | Python, überwacht einen Ordner, in den die Aufnahme-Software speichert |
| **OpenLiveStacker** | ZWO, ToupTek, UVC, **DSLR über libgphoto2** | Darks, Flats, Dark-Flats (Bibliothek mit Namen) | FFT-Verschiebung, Derotation für Alt-Az | Android/Linux, Web-Oberfläche. Am nächsten an unserem Fall |
| **Seestar** (ZWO) | eingebaut | Darks automatisch, keine Flats | – | Geschlossenes System |

Gemeinsamer Ablauf: **Dark (und Bias) abziehen → durch Flat teilen → Sterne finden → Verschiebung (und
Drehung) bestimmen → zum Stapel mitteln → Anzeige automatisch strecken (nur die Anzeige).** Live-Stacks
sind ein Vorschau- und Beobachtungswerkzeug; für das Endbild stapelt man die RAWs später sorgfältig.

## 6. Kalibrier-Bibliothek

Alle Darks, Flats, Bias und Dark-Flats aus **allen** Sitzungen. Was zu welchen Lights passt, entscheiden **allein die Daten
der Bilder** – in welcher Sitzung oder Nacht sie entstanden, spielt keine Rolle (`studio/saetze.py`). PixInsight, Siril, der
Rechner und der [Live-Stack](#5-live-stack) folgen denselben Regeln.

Einzusortieren gibt es nichts, und eine Datenbank auch nicht: Was als RAW in `Astro/<Sitzung>/darks/`, `flats/`, `biases/`
oder `darkflats/` liegt, gehört dazu – aufgenommen, [von der Karte nachgeladen](#bilder-von-der-karte-nachladen) oder von
Hand hineinkopiert. Dazu kommen die **Masters**, gemittelte Kalibrierbilder als FITS:

```
~/Pictures/6D-Tethering/Astro/Bibliothek/
  bias/       MASTER-BIAS_ISO3200_21C_n40_20261118-1530.fits
  darks/      MASTER-DARK_ISO3200_30s_14C_n20_20261118-2350.fits
  flats/      MASTER-FLAT_24mm_f4_ISO400_n25_20261119-0130.fits
  darkflats/  MASTER-DARKFLAT_ISO400_1-50s_30C_n25_20261119-0140.fits
```

Ein **Satz** sind Bilder eines Ordners mit denselben Aufnahmedaten, dazu ihr Master:
- **Darks:** gleiche Kamera, ISO und Zeit (±5 %), geteilt nach der Sensortemperatur – an Lücken ab 3 °C (kalt begonnen,
  später warm wiederholt) und so, dass ein Satz höchstens 10 °C umfasst. „Darks“ unter 0,8 s zählen nicht, das sind Bias.
- **Flats:** gleiche Kamera, ISO und Optik. Nach mehr als 30 min Pause beginnt ein neuer Satz, denn inzwischen kann die
  Optik gewechselt haben.
- **Bias:** gleiche Kamera und ISO. **Dark-Flats:** dazu gleiche Zeit (±10 %).

### Was zu welchen Lights passt

| Typ | Muss stimmen | Spielt keine Rolle |
|---|---|---|
| **Darks** | Kamera, ISO, Zeit (±5 %), mittlere Temperatur (±5 °C, [einstellbar](#karte-und-verwaltung)) | Sitzung, Optik |
| **Flats** | Kamera und [Optik](#optik-am-lichtabfall-erkennen) | Sitzung, ISO, Zeit, Temperatur |
| **Bias** | Kamera, ISO | alles andere |
| **Dark-Flats** | Kamera, ISO und Zeit der **Flats** (±25 %, Av schwankt um Drittelstufen) | alles andere |

Die Werte der Lights kommen aus 25 bis 50 über die Serie verteilten Bildern, die Temperatur ist ihr Median: Der Sensor
kühlt oder erwärmt sich im Lauf der Nacht, ein einzelnes Light wäre nicht typisch. Lights unter 0,8 s brauchen keine Darks.

**Passen mehrere Sätze**, gewinnt in dieser Reihenfolge:
1. Rohbilder vor einem reinen Master – WBPP nimmt unsere FITS-Masters nicht;
2. ab 10 Bilder vor weniger – ein Master aus wenigen bringt sein Rauschen in jedes Light;
3. bei Darks die nähere Temperatur (Unterschiede bis 2 °C zählen nicht);
4. der zeitlich nächste Satz – Hotpixel und Staub ändern sich mit der Zeit.

**Passt keiner:**
- **Darks:** notfalls der nächste **kältere** Satz, bis zum Doppelten der erlaubten Abweichung und mit Warnung. Er zieht zu
  wenig ab, trifft aber die Hotpixel. Einen zu warmen nimmt das Studio nie, er zöge zu viel ab.
- **Flats:** keine. Ein Flat einer anderen Optik macht helle oder dunkle Ecken, wo vorher keine waren.
- **Bias, Dark-Flats:** Es geht auch ohne. Mit Darks steckt der Offset schon in ihnen, sonst dient der Schwarzwert der
  Kamera.

**Temperatur:** Bei ~6 °C je Verdopplung sind 5 °C schon etwa Faktor 1,8 im Wärmesignal – ±3 °C ist besser, wenn genug Sätze
da sind. Ist eine der Temperaturen unbekannt, zählt der Satz als gerade noch passend.

**Im Live-Stack** gelten dieselben Regeln, mit drei Unterschieden:
- Mit **Dark-Optimierung** kommen auch andere Temperaturen und die 0,5- bis 4-fache Zeit in Frage, denn der Faktor k gleicht
  sie aus. Gleiche Zeit bleibt bevorzugt, dann zählt die nächste Temperatur.
- Unter gleich guten Sätzen nimmt er einen mit **fertigem Master**, damit es sofort losgeht. Fehlt der Master, baut er ihn.
- **Flats bietet er an**, statt sie von selbst zu nehmen ([Live-Stack bedienen](#live-stack-bedienen)).

### Optik am Lichtabfall erkennen

Kennt das EXIF Blende und Brennweite, müssen sie stimmen (Blende ±6 %, Brennweite ±3 %, gleiches Objektiv). Ein **Teleskop**
oder manuelles Objektiv meldet der Kamera nichts – zwei verschiedene Optiken sehen im EXIF dann gleich aus. Deshalb misst das
Studio am Bild (`studio/lichtabfall.py`): Der Himmel der Lights wird zum Rand hin genauso dunkler wie ein Flat derselben
Optik. Es teilt einige Lights durch das Flat und sieht nach, wie viel kreisförmiger Abfall zwischen Mitte und Ecke übrig
bleibt, der **Rest**. Schräge Verläufe (Stadtlicht, Mond) zählen nicht. Bis 12 % Rest passen die Flats.

- **Gemessen** an der echten 6D (371 Lights, 3 Sätze Flats, 2 Optiken): Mit den richtigen Flats bleiben typisch 2–7 %, in
  einzelnen Bildern höchstens 13 %; mit den falschen 25–49 %.
- **Dauer:** ~0,35 s je Bild, nur beim ersten Mal. Die Messwerte bleiben in `.vorschau/lichtabfall/`.
- **Nicht messbar** (sehr dunkler Himmel, Landschaft, Wolken): Das Studio nimmt die Flats trotzdem, mit Warnung.
- **Nicht zu erkennen** ist dieselbe Optik mit gewandertem Staub oder gedrehter Kamera. Darum gewinnt unter passenden Flats
  der zeitlich nächste Satz, und ab 30 Tagen Abstand kommt ein Hinweis.

### Karte und Verwaltung

**Karte „Kalibrier-Bibliothek“** (rechts): alle Sätze nach Typ, mit Zeit, Temperatur bzw. Optik, Anzahl und Tag.
- Grün mit **✓** vorn: passt zum letzten Light (Dark-Flats: zu den letzten Flats).
- **Ecken** bei Flats: wie viel dunkler die Ecken sind – daran unterscheiden sich die Optiken.
- **Master:** ✓ aktuell · ↻ überholt · – fehlt · ! zu wenige Bilder (ab 3). Einen fehlenden Master braucht nur der
  Live-Stack, und er baut ihn selbst; **n Masters bauen** erledigt das vorab.
- **Geführt aufnehmen …** und **Verwalten …** führen zum [Assistenten](#geführt-aufnehmen) und zur Verwaltung.

**Bilder → Kalibrier-Bibliothek → Sätze und Bedarf:**
- **Was die Sitzungen bekommen:** je Sitzung die Werte der Lights und der gewählte Satz jedes Typs. ✓ passt · ⚠︎ fehlt oder
  passt nur halb, mit Grund darunter · – fehlt, geht aber auch ohne. **Darks aufnehmen …** und **Flats aufnehmen …** starten
  den Assistenten, **Zum Nachladen** führt zu Bildern, die noch auf der Karte liegen.
- **Alle Sätze:** ISO, Zeit, Temperatur (mit Spanne) bzw. Optik und Helligkeit, Anzahl, Tag, Sitzung, Master, verwendet für.
  **Zeigen** öffnet die Bilder. **✕** nimmt den Satz heraus: Die Rohbilder kommen nach `verworfen/` (zurücklegen geht), der
  Master wird gelöscht.
- **Darks dürfen abweichen um** ±3 bis ±10 °C, Vorgabe ±5 (in `Bibliothek/einstellungen.json` 1–20).

**So sieht die Auswahl für die echten Sitzungen aus** (Stand 26.12.2026):

| Sitzung | Lights | Darks | Flats (Rest) |
|---|---|---|---|
| M31, Ziel, Orion, Orion-M42 (26.12.) | ISO 800 · 30 s · 17–23 °C | 30 vom 26.12. (20 °C) | 30 vom 26.12. (1–3 %) |
| Orion (21.12.) | ISO 800 · 30 s · 16 °C | 20 vom 21.12. (19 °C) | 50 vom 22.12. (1 %) |
| M42-Orion (16.12.) | ISO 400 · 15 s · 25 °C | 20 vom 16.12. (25 °C) | 25 vom 16.12. (2 %; mit den anderen 41–44 %) |
| TenneMilkyway (18.11.) | ISO 800 · 3,2 s · 36 °C · 24 mm f/4 | 20 vom 18.11., 9 °C kälter, mit Warnung | keine – alle gehören zu einer anderen Optik |

Im Live-Stack aus je 5 dieser Lights schrumpfte der Randabfall mit den gewählten Flats von −28 % auf +2 % (M31), von −26 % auf
+4 % (Orion-M42) und von −10 % auf −2 % (M42-Orion).

**Platz:** Die Rohbilder bleiben in ihrer Sitzung (~25 MB je Bild). Wer alte Sitzungen löscht, sollte die Ordner mit den
Kalibrierbildern behalten: Ist nur noch der Master da, nutzen ihn Live-Stack und Siril, PixInsight nicht.

### Gemeinsame Bibliothek auf dem Rechner

Der [Rechner](#10-rechner-talos) bewahrt **Master-Bias und -Darks** für alle Computer auf, auf denen das Studio läuft. Nur die
fertigen Masters, keine Rohbilder, und keine Flats: Die gelten nur für eine Optik und veralten, sobald der Staub wandert.

- **Einrichten:** je Computer einmal Adresse und Schlüssel ([im Studio](#rechner-einrichten--im-studio)) – auch über **Rechner
  einrichten …** in der Karte „Kalibrier-Bibliothek“.
- **Ablegen:** Baut das Studio einen Master-Bias oder -Dark, legt es ihn gleich auf dem Rechner ab. Was es schon vorher gab
  oder was ohne Verbindung entstand, legt **n Masters von hier ablegen …** nach. Eine neue Fassung desselben Satzes (mehr oder
  weniger Bilder) ersetzt dort die alte.
- **Angeboten bekommen:** Nach dem 1., 3. und 10. Light vergleicht der Live-Stack die Masters auf dem Rechner mit denen hier,
  nach [denselben Regeln](#was-zu-welchen-lights-passt). Er fragt, wenn hier keiner passt oder der dort **deutlich** besser
  ist: Belichtungszeit gleich statt nur ähnlich, mehr als 2 °C näher, ab 10 Bilder statt weniger, oder mehr als 30 Tage näher
  an den Lights. Von selbst holt er nichts.
- **Selbst holen:** Die Karte „Kalibrier-Bibliothek“ listet unter **Auf talos** (Name des Rechners), was hier noch fehlt;
  ✓ passt zum letzten Light. **Holen** (oder **Alle n holen**) kopiert nur, danach stehen die Masters in der Auswahl des
  Live-Stacks. **✕** löscht den Master auf dem Rechner, Kopien auf anderen Computern bleiben.
- **Unterwegs:** Geholte Masters liegen in der Bibliothek hier und gelten für alle Sitzungen, auch ohne Verbindung. Talos ist
  bisher nur im Heimnetz erreichbar ([Tailscale](#rechner-einrichten--linux-pc) fehlt noch) – vor einer Nacht draußen also zu
  Hause holen. Ist er nicht erreichbar, stapelt das Studio mit dem, was hier liegt.
- **Größe:** 80 MB je Master der 6D – im Heimnetz ein paar Sekunden, über Mobilfunk mit 20 Mbit/s etwa eine halbe Minute.
- **PixInsight** nimmt auch diese Masters nicht; WBPP braucht weiter die Rohbilder.
- Der Simulator legt nichts ab – seine Masters sind erfunden.

## 7. Kalibrierbilder aufnehmen

Drei Wege führen in die Bibliothek: die geführte Aufnahme, eine [Serie](#serie-für-stacking) mit Bildtyp Dark, Bias, Flat oder
Dark-Flat, und von Hand in den Ordner einer Sitzung kopierte RAWs. Entscheidend ist, dass die RAWs auf dem Mac liegen: Serien
laden sie in der Vorgabe.

### Geführt aufnehmen

**Geführt aufnehmen …** in vier Schritten:

1. **Was?** Bias, Darks, Flats oder Dark-Flats – mit Erklärung, wann und wie viele.
2. **Kamera vorbereiten.** Automatisch geprüft:
   - **Bias:** Moduswahlrad M und ISO wie die Lights; das Studio stellt 1/4000 ein.
   - **Darks:** Moduswahlrad B oder M, ISO, Zeit und Temperatur wie die Lights. **Darks unter 1 s sperrt der Assistent** (auch
     der Server) – das wären nur Bias, typisch, wenn die Kamera nach den Bias noch auf 1/4000 steht. Gibt es noch keine
     Lights, erinnert er daran, die Zeit der Lights einzustellen.
   - **Flats:** Moduswahlrad Av (oder M), Blende wie die Lights (Warnung, wenn nicht), ISO bis 800. Nach dem ersten Flat
     misst das Studio die Helligkeit und meldet „zu dunkel: +1…+2 EV“ oder „gut“.
   - **Dark-Flats:** Moduswahlrad M; ISO und Zeit der letzten Flats stellt das Studio selbst ein. Bei Flats unter 1 s weist
     es darauf hin, dass der Master-Bias meist reicht.

   Zum Abhaken je Typ, z. B. Objektivdeckel drauf, Sucher abgedeckt (Okularabdeckung am Gurt), **Rauschreduzierung bei
   Langzeitbelichtung aus** (sonst macht die 6D nach jedem Bild selbst ein Dark), Bildqualität RAW. Bei Flats: gleichmäßige
   Lichtquelle (weißes T-Shirt + Tablet oder Dämmerungshimmel), Fokus/Blende/Brennweite/Drehung unverändert,
   Belichtungskorrektur +1 EV.
3. **Aufnehmen:** Anzahl (Bias 40, Darks 20, Flats und Dark-Flats 25) und bei Darks im Modus B die Zeit (vorbelegt mit der
   Zeit der Lights), mit Dauer und Download-Zeit (~25 s je RAW über den Hotspot). Die Serie lädt nur RAWs.
4. **Master erstellen** startet von selbst, sobald alle RAWs auf dem Mac sind.

**Für eine bestimmte Sitzung:** **Darks aufnehmen …** (oder Bias) in der Verwaltung und in [Schritt 1](#schritt-1-prüfen)
übernimmt ISO, Zeit und Temperatur ihrer Lights. Das Studio stellt ISO und Zeit ein (Modus B; in M bis 30 s, nur Zeiten, die es
dort gibt), die Bilder kommen nach `<Nacht>_Darks/darks/` bzw. `<Nacht>_Bias/biases/`. Nach jedem Dark vergleicht es die
Sensortemperatur mit den Lights: zu kalt – weiter belichten oder Livebild laufen lassen; zu warm – abkühlen lassen. Es bricht
nicht ab; was nicht passt, wird ein eigener Satz für andere Nächte, sobald die Temperaturen weit genug auseinanderliegen.
**Flats aufnehmen …** hilft nur, solange die Optik noch so steht wie bei den Lights.

### So entstehen die Masters

Von selbst nach jeder Serie Kalibrierbilder mit RAWs auf dem Mac (ab 3), nach dem Nachladen von der Karte und wenn der
Live-Stack einen braucht – immer aus dem ganzen Satz. Kommen Bilder dazu, gehen welche weg oder gibt es für Flats inzwischen
Dark-Flats oder Bias, gilt der Master als überholt und wird bei nächster Gelegenheit ersetzt. PixInsight und Siril arbeiten mit
den Rohbildern und brauchen keine Masters.

**κσ-Mittel** (`calib.build_master`): zwei Durchgänge über die RAWs, ohne alle 20-MP-Bilder gleichzeitig im Speicher.
Durchgang 1: robuste Mitte und Streuung je Pixel ohne Minimum und Maximum (bei 3–4 Bildern = Median; die Streuung wird für
das Weglassen korrigiert und ist nie kleiner als das Rauschen eines Einzelbilds). Durchgang 2: Mittelwert aller Werte
innerhalb 3σ. Ein Treffer kosmischer Strahlung fällt so auch bei nur 4 Bildern heraus; ohne Ausreißer ist das Ergebnis
gleich dem einfachen Mittel (Abweichung 0,17 ADU bei 10 Bildern).

**Master-Flat:** Von jedem Flat wird der Master-Dark-Flat abgezogen, sonst der Master-Bias gleicher ISO, sonst der
Schwarzwert. Dann wird jedes Flat auf die Helligkeit des ersten gebracht (Median des Grüns im mittleren Drittel) – im Modus
Av schwankt die Zeit, und eine Tablet-Lichtquelle flackert. Erst danach das κσ-Mittel. Gespeichert wird in ADU ohne Offset;
die Helligkeit (Anteil bis zur Sättigung, ideal 30–60 %) und der Lichtabfall zur Ecke stehen im Kopf und in der Tabelle.
Kommen Dark-Flats erst nach den Flats, baut das Studio die Master-Flats, zu denen sie passen, danach von selbst neu.

**FITS-Kopf:** `ISOSPEED`, `EXPTIME`, `CCD-TEMP`, `TEMPMIN/MAX`, `NCOMBINE`, `INSTRUME`, `DATE-OBS`, `BAYERPAT`, `MEDIAN`,
`NOISE`, `HOTPIX`; Optik `FNUMBER`, `FOCALLEN`, `LENS`; bei Flats `FLATLVL` (Helligkeit), `VIGNET` (Lichtabfall zur Ecke),
`FLATCAL` (was abgezogen wurde); `SOURCE`/`FIRSTIMG` (Sitzung und erstes Bild). Daten als 32-Bit-Gleitkomma 0…1, Zeilen
[von unten](#fits-von-unten-nach-oben) (FITS-Standard, wie Siril RAWs einliest).

**Optik** (Blende, Brennweite, Objektiv) kommt aus dem EXIF der CR2 (`FNumber`, `FocalLength`, `LensModel`). Manuelle
Objektive ohne Kontakte melden keine Blende – dann zählt nur, was bekannt ist.

**Sensortemperatur:** aus dem Canon-MakerNote der CR2 (CameraInfo, Byte 0x1B − 128 = °C). Für die 6D an einer echten CR2
geprüft – ISO, Blende und Zeit an den Nachbarpositionen stimmen mit den EXIF-Werten überein.

## 8. Bildverwaltung

**Anzeige: Bilder** (<kbd>B</kbd>). Links die Quellen, rechts die Bilder als Vorschau.

### Quellen

Die Bildverwaltung zeigt immer die Kamera-Ablage (`~/Pictures/6D-Tethering`) **und** die Simulator-Ablage
(`…/Simulator`) – die des laufenden Studios zuerst. So sind die Live-Stacks der Kamera auch im Simulator-Studio zu sehen.
Je Ablage:

- **Ergebnisse** – alle Live-Stacks, Siril- und PixInsight-Ergebnisse (auch fertig entwickelte JPEG/TIFF) aller
  Sitzungen, neueste zuerst.
- **Sitzungen** `Astro/<Nacht>_<Objekt>/` mit Lights, Darks, Bias, Flats, Dark-Flats, Live-Stack, Siril-Ergebnissen,
  PixInsight-Ergebnissen und Aussortierten.
- **Einzelaufnahmen** aus dem normalen Kamerabetrieb (Auslösen, Bulb), je Nacht.
- [**Kalibrier-Bibliothek**](#karte-und-verwaltung) – alle Sätze, und was jede Sitzung davon bekommt.
- **Masters (FITS)** – die gemittelten Kalibrierbilder zum Ansehen.

RAW und JPEG gleichen Namens sind ein Eintrag, ebenso FITS und PNG eines Live-Stacks.

### Ansehen und auswählen

**Klick** wählt aus oder ab, **Shift-Klick** einen Bereich, „Alle“ alles. **Doppelklick** zeigt groß, darunter die
Aufnahmedaten aus EXIF bzw. FITS-Kopf: Zeit, ISO, Belichtung, Sensortemperatur, Brennweite, Blende, Objektiv, Dateien.

Vorschaubilder entstehen beim ersten Mal und liegen in `.vorschau/thumbs/`:
- JPEG und PNG in etwa 0,1 s;
- RAW ohne JPEG über sips (macOS; unter Linux rawpy und Pillow) in etwa 0,7 s;
- FITS über numpy in etwa 0,3 s;
- XISF (z. B. WBPP-Master) über einen eigenen Leser (`imaging.read_xisf`: unkomprimiert oder zlib, auch mit
  Byte-Shuffle) in etwa 0,2 s für ein ganzes 6D-Bild.

### Aktionen der Leiste

| Aktion | Was passiert |
|---|---|
| **Mit PixInsight / Siril entwickeln** | bei gestapelten FITS oder XISF (Gruppe „Ergebnisse“, Live-Stack, Siril- und PixInsight-Ergebnisse) – wie [Schritt 3](#schritt-3-fertig-entwickeln), mit dem gewählten Programm |
| **Öffnen mit …** | in einem installierten Programm: PixInsight, Siril, GraXpert, Starry Landscape Stacker, Astro Pixel Processor, StarTools, Affinity Photo, Photoshop, Lightroom, darktable, Vorschau (gesucht in `/Applications`, auch eine Ebene tiefer wie bei PixInsight). Angeboten wird nur, was mit den Dateien umgehen kann; bei RAW+JPEG bekommt z. B. Starry Landscape Stacker das JPEG. |
| **Finder** | zeigt die Datei im Finder |
| **Aussortieren / Zurücklegen** | verschiebt Bilder (RAW und JPEG zusammen) nach `<Sitzung>/verworfen/<Ordner>/` und zurück. Export und Siril lassen sie weg. Nichts wird gelöscht. |
| **In Sitzung übernehmen …** | Einzelaufnahmen als Lights (oder Kalibrierbilder) in eine Sitzung verschieben, nach der Namenskonvention benennen (Zeit, ISO, Belichtung und Blende aus dem EXIF) und in `serie.csv` eintragen (Spalte „geladen“: „übernommen“). Die Nummern laufen mit den Serien fort. |

Unter der Leiste steht, welche Programme gefunden wurden und welche freien fehlen.

## 9. Nachbearbeitung

Ist in der Bildverwaltung eine Sitzung gewählt, steht oben ihr Ablauf in drei Schritten; ein ✓ zeigt, was erledigt ist.
Darüber **Nachbearbeiten mit PixInsight | Siril | Rechner**: das Programm für Stapeln und Fertig entwickeln (nur
installierte; die Wahl merkt sich der Browser, ohne Wahl PixInsight). **Rechner** ist PixInsight auf einem zweiten
Rechner, z. B. einem Linux-PC mit Grafikkarte – einzurichten mit **+ Rechner**, siehe [Kapitel 10](#10-rechner-talos).

### Schritt 1: Prüfen

- **Bestand:** Anzahl der Lights mit ISO, Zeit und Temperatur, dann je eine Zeile für Darks, Flats, Bias und Dark-Flats:
  welchen Satz sie bekommen, aus welcher Nacht, und warum er passt ([Regeln](#was-zu-welchen-lights-passt)).
- **⚠︎** steht für Darks oder Flats, die fehlen oder nur halb passen. **Darks aufnehmen …** und **Flats aufnehmen …** führen
  zur geführten Aufnahme, bei Darks mit ISO, Zeit und Temperatur der Lights.
- **Karte:** Liegen RAWs der Sitzung nur auf der Speicherkarte (Serie mit „Auf den Mac: nichts“ oder „nur JPEG“), steht hier
  eine Warnung mit [**Von der Kamera laden**](#bilder-von-der-karte-nachladen).
- **Lights prüfen** (etwa 0,3 s je Light) meldet Strichspuren, Unschärfe, Wolken, Tau, Dach oder Baum im Bild, hellen
  Himmel und **andere Bildausschnitte**. **N auslesen …** zeigt die Bilder zum Durchblättern und legt die unbrauchbaren
  nach `verworfen/` – siehe [Lights auslesen](#lights-auslesen). An der Beispielsitzung TenneMilkyway: 50 Lights in
  Ordnung, 19 ab Bild 0038 mit anderem Ausschnitt.

### Lights auslesen

Wolken, Tau, ein Dach im Bild, Wind: **Lights prüfen** (Schritt 1) misst jedes Light und vergleicht es mit den anderen
der Sitzung – wie SubframeSelector in PixInsight. **N auslesen …** öffnet die Ansicht zum Entscheiden – wie Blink.
Dauer auf einem M1: 13 s für 50 Lights.

**Die Ansicht:**
- Oben das Bild, bewölkte Felder rot markiert (**Wolken markieren**), darauf Bildnummer, Uhrzeit und die Gründe.
  **▶︎ Abspielen** blättert die Serie durch, auf Wunsch **nur die, die bleiben**.
- Darunter drei Zeilen über der Zeit: **Wolken** (Anteil des Bilds), **Lichtverlust** der Sterne und **FWHM**
  (Sterndurchmesser). Ein Balken je Light, hoch ist schlecht, die Linie ist die Grenze. Dieselben Werte **Als Tabelle**.
- **Strenge** setzt die Vorauswahl; an jeder Stufe steht, wie viele sie aussortiert. Danach lässt sich jedes Bild von
  Hand ändern.
- Unten steht, wie viele Lights und wie viel Belichtungszeit bleiben. Der Knopf rechts daneben übernimmt die Auswahl.

| Bedienung | Wirkung |
|---|---|
| Klick auf einen Balken oder eine Tabellenzeile | dieses Bild zeigen |
| <kbd>←</kbd> <kbd>→</kbd> | voriges, nächstes Bild |
| <kbd>P</kbd> | abspielen, anhalten |
| Leertaste oder <kbd>X</kbd> | Bild aussortieren oder behalten |
| Umschalt-Klick auf einen Balken | alle bis dorthin genauso setzen wie das gezeigte Bild – ein Wolkenband in einem Zug |
| <kbd>Esc</kbd> | schließen, ohne etwas zu ändern |

| Strenge | Wolken bis | Sterne schwächer bis | verdeckt bis | FWHM bis | Sternform bis | Himmel bis |
|---|---|---|---|---|---|---|
| locker | 30 % des Bilds | 40 % | 15 % | 1,5× | 1,5× | 1,7× |
| **mittel** (Vorgabe) | 10 % | 25 % | 5 % | 1,3× | 1,3× | 1,4× |
| streng | 2 % | 12 % | 1 % | 1,15× | 1,15× | 1,2× |

FWHM, Sternform und Himmel gelten als Vielfaches des Üblichen in dieser Serie. Immer auffällig sind Lights mit
**anderem Bildausschnitt**, mit kaum Sternen und nicht lesbare Dateien – und, egal wie die übrigen aussehen:
- **Strichspuren:** Sterne mindestens doppelt so lang wie breit. Die Nachführung lief nicht mit.
- **Stark unscharf:** FWHM ab 4 px, die Sterne sind Scheiben.

Ist **kein einziges** Light brauchbar, steht das in Schritt 1 und in der Rückfrage vor dem Stapeln: Ausrichten lässt sich
dann nichts. Von ungeprüften Lights sieht sich das Studio beim Stapeln zuerst 8 an (~3 s) und hört auf, wenn alle so sind.

**Gelöscht wird nichts:** Aussortierte liegen in `<Sitzung>/verworfen/lights/`. **Auslese ansehen …** zeigt später alle
wieder, auch die aussortierten; wer eins behält, legt es damit zurück. Kommen neue Lights dazu, heißt es „neue Lights
seither“ → **Neu prüfen**. Sind auffällige Lights noch dabei und nicht ausgelesen, fragt das Studio vor dem Stapeln nach.
Messwerte und Entscheidung stehen in `<Sitzung>/.pruefung.json`.

**So rechnet es** (`studio/auslese.py`):
- **Bildfeld:** Über die Sterne wird jedes Light einem Feld zugeordnet; das größte ist das Hauptfeld. Verglichen werden
  nur Lights des Hauptfelds mit gleicher ISO und Belichtung (±10 %), ab 3 Stück.
- **Wolken:** Himmelshelligkeit in 24 × 36 Feldern. Der klare Himmel ist eine Fläche durch die dunkelsten Bilder, die
  sich mit der Zeit langsam ändern darf – Mond, Stadtlicht und Dämmerung zählen deshalb nicht als Wolken. Ein Feld gilt
  ab 8 % mehr Helligkeit als bewölkt, bei verrauschtem Himmel erst später.
- **Lichtverlust:** Lichtmenge derselben (bis zu 600) Sterne gegenüber den besten Bildern. Findet auch Wolken, die kein
  Stadtlicht anleuchtet, und Tau auf der Linse.
- **Verdeckt:** Anteil der Felder, die mehr als 25 % dunkler sind (Dach, Baum).
- **Strichspuren und Unschärfe:** feste Grenzen, gemessen im 7×7-Fenster um die 300 hellsten Sterne des halbierten Bilds.
  Gute Nächte der 6D: Sternform 1,1–1,2, FWHM 1,8–2,0 px. Ohne Nachführung (26.12.2026, 30 s, ~180 mm): 3,4–4,0 und 4,3 px.

**Gemessen** an 50 Lights vom 21.12.2026 (ISO 800, 30 s, f/4), durch die ein Wolkenband zog. „Flecken“ ist der
Unterschied zwischen hellster und dunkelster Stelle des Himmels im Mittel der Bilder, „Signal zu Rauschen“ der Verlust
gegenüber allen 50:

| Auswahl | bleiben | Flecken im Himmel | Signal zu Rauschen |
|---|---|---|---|
| alle | 50 | 40 % | – |
| locker | 31 | 7,1 % | −14 % |
| mittel | 24 | 3,7 % | −24 % |
| streng | 21 | 1,2 % | −28 % |

Bei M42 (24 klare Lights) sortiert keine Stufe etwas aus. Bei TenneMilkyway vom November findet jede Stufe die 19 Lights
mit anderem Ausschnitt, „streng“ zusätzlich vier mit dem Dach am Rand.

**Grenzen:** Gleichmäßige Bewölkung über die **ganze** Serie fällt nicht auf – es fehlt der Vergleich. Einzelne
Satelliten- und Flugzeugspuren meldet die Prüfung nicht; die verwirft das Stapeln pixelweise.

### Bilder von der Karte nachladen

Bei einer Serie mit „Auf den Mac: nichts“ oder „nur JPEG“ bleiben die RAWs auf der Karte; bis zum 26.12.2026 war das für
Darks, Bias und Flats die Vorgabe. `serie.csv` hält fest, wie jedes Bild heißen soll und wie es auf der Karte heißt.
**Von der Kamera laden** (Schritt 1) holt, was fehlt:

- **Was:** nur RAWs, auch Lights (Serie mit „nur JPEG“). JPEGs bleiben auf der Karte, zum Stapeln braucht sie niemand.
- **Zuordnung:** gleicher Kamera-Dateiname **und** passende Aufnahmezeit. Der Name allein genügt nicht: Nach
  `IMG_9999` geht es bei `IMG_0001` weiter, und alte Bilder können genauso heißen. Wie weit die Kamera-Uhr von der des
  Macs abweicht, liest das Studio aus den schon geladenen Bildern der Sitzung (bei M42 am 16.12.: 59 min 34 s
  nach); dann dürfen 2 h fehlen. Ist noch keins geladen, gelten 26 h (falsche Zeitzone).
- **Ablauf:** Die Kamera listet ihre Dateien, das Studio fragt die neuesten zuerst ab. Dann lädt es ein Bild nach dem
  anderen und schreibt `serie.csv` nach jedem fort. Bricht die Verbindung ab, holt ein zweiter Klick den Rest. Neue
  Aufnahmen gehen vor, das Nachladen wartet so lange.
- **Sicher:** Auf der Karte ändert sich nichts, auf dem Mac wird nichts überschrieben.
- **Nicht gefunden** (gelöscht, andere Karte): steht danach so in `serie.csv`; statt der Warnung bleibt ein Hinweis
  mit **Nochmal suchen**.
- **Dauer:** am Kabel 919 MB in 53 s (45 RAWs und JPEGs, mit gphoto2 über das Studio gemessen), über den Hotspot
  ~20 s je RAW.

**Rückfrage vor dem Stapeln:** Schritt 2 fragt nach (laden, trotzdem stapeln oder abbrechen), wenn
- passende Darks oder Flats fehlen – auch, wenn nur kältere Darks da sind;
- auf der Karte mehr davon liegt als auf dem Mac, oder dort noch Lights liegen;
- auffällige Lights noch nicht ausgelesen sind, oder kein einziges brauchbar ist (Strichspuren, Unschärfe).

Bei PixInsight und Rechner zählt ein Master aus der Bibliothek nicht, denn WBPP nimmt unsere FITS-Masters nicht. Fehlende
Bias allein lösen keine Rückfrage aus: Darks enthalten den Offset schon.

### Schritt 2: Stapeln

Läuft im Hintergrund, mit Schritt und Fortschritt; danach löscht das Studio die Zwischenbilder.

- **Mit PixInsight stapeln** legt `pixinsight/Rohbilder/` an und startet WBPP ohne Oberfläche: kalibrieren, debayern,
  bewerten und gewichten, ausrichten, lokal normalisieren, stapeln, Ränder beschneiden. Darüber der Fortschritt mit den
  Schritten von WBPP auf Deutsch (z. B. „Schritt 24/31: Lokal normalisieren · 12 Lights · 3.2 s“). Ergebnis:
  `pixinsight/wbpp_<Anzahl>x<Zeit>s.xisf` (das beschnittene Master-Light). Danach werden die Zwischenbilder gelöscht – bei
  12 Lights 7,8 GB; die Masters (`wbpp/master/`) und Protokolle (`wbpp/logs/`) bleiben. Schritte, die WBPP als
  fehlgeschlagen meldet, stehen als Warnung im Auftrag.
- **Mit Siril stapeln** legt den Arbeitsordner an und lässt Siril (`siril-cli`) laufen: kalibrieren, debayern, ausrichten,
  stapeln. Fortschritt z. B. „Schritt 7/9: Lights ausrichten · 71 %“. Danach werden die Zwischenbilder (`process/`)
  gelöscht, bei 69 Lights der 6D rund 40 GB. Masters und Ergebnis bleiben.
- **Auf dem Rechner stapeln:** wie PixInsight, aber auf talos – siehe [Was passiert](#was-passiert).
- **Ordner für WBPP** bzw. **Siril-Skript:** nur anlegen, zum Starten von Hand in PixInsight oder Siril.

**Dauer** auf einem M1 (8 Kerne, 16 GB): WBPP etwa 10 s je Light plus 1 s je Kalibrierbild (12 Lights, 20 Darks, 30 Bias:
2 min 30 s), Siril etwa 2,6 s je Light. Auf talos ist WBPP etwa 1,4× so schnell.

**Welche Kalibrierbilder mitgehen:** nur passende, nach den Regeln der [Kalibrier-Bibliothek](#was-zu-welchen-lights-passt) und
aus allen Sitzungen – Schritt 1 zeigt sie vorher. Was aus der eigenen Sitzung draußen bleibt, nennt `LIESMICH.txt`. Bei
TenneMilkyway sind das 10 Bias mit ISO 3200, die sonst einen falschen Master-Bias ergäben. Masters nimmt WBPP nur als XISF,
unsere sind FITS; Sätze ohne Rohbilder zählen für PixInsight deshalb nicht.

Was genau in den Ordnern liegt: [Ordner für PixInsight](#ordner-für-pixinsight), [Ordner für Siril](#ordner-für-siril).

### Bänder und Gradient entfernen

Dünner Dunst, von unten angeleuchtet, zieht während der Serie durchs Bild und bleibt im Stapel als breite, schräge
Bänder stehen; Stadtlicht hellt eine Seite auf. Darks und Flats helfen nicht, denn es ist echter Himmel.
GradientCorrection von PixInsight nimmt beim Fertig-Entwickeln nur den groben Verlauf weg.

**Bänder/Gradient …** am Stapel (Schritt 3) öffnet eine Ansicht mit dem hart gestreckten Bild:
1. **Nebel einkreisen.** Das Studio schlägt Bereiche vor: ausgedehnt und deutlich heller oder röter als der Himmel
   ringsum – Nebel und die Höfe heller Sterne. Auf freiem Himmel ziehen legt eine Ellipse an; Ellipsen lassen sich
   verschieben, vergrößern und löschen. **Was flächig ist und nicht eingekreist, verschwindet.**
2. **Stufe wählen:**
   | Stufe | Wofür |
   |---|---|
   | **Gradient und schmale Bänder** (Vorgabe) | Dunstbänder und Flecken; nimmt am meisten weg |
   | **Gradient und breite Bänder** | weiche, breite Bänder; schmale Streifen bleiben stehen |
   | **nur Gradient** (Vorgabe unter 50 mm Brennweite) | Milchstraße und bildfüllende Nebel – die anderen Stufen nähmen sie mit weg. Ohne Brennweite im EXIF (manuelles Objektiv) erinnert ein Hinweis daran. |
3. **Ergebnis** zeigt die Vorschau (1–2 s), **Entfernen** rechnet in voller Auflösung (etwa 20 s auf einem M1).

Ergebnis ist ein neuer linearer Stapel `<Stapel>_ohne-gradient` neben dem Original – für „Fertig entwickeln“ mit jedem
Programm, auf Wunsch gleich anschließend. Ist der ursprüngliche Stapel danach neu entstanden, steht „veraltet“ dabei.
Bereiche und Einstellungen merkt sich die Sitzung (`.himmel.json`); ein neuer Stapel derselben Sitzung übernimmt sie.

**So rechnet es** (`studio/himmel.py`, nur numpy):
- Raster aus Medianen über 12 × 12 Pixel; einzelne schwache Sterne fallen heraus.
- Maske: helle Sterne mit ihrem Hof und die eingekreisten Bereiche. Ein Hof zählt nur zusammen mit einem Sternkern,
  sonst gälten die Kanten der Bänder als Stern.
- Modell: Gauß-Mittel des freien Himmels, erst mit σ = 70, dann 36 Pixel (breite Bänder: 160). Unter der Maske gilt die
  gröbere Umgebung. „Nur Gradient“ ist eine Fläche 2. Ordnung. Abgezogen wird je Farbe, die mittlere Helligkeit bleibt.
- Dazwischen wahlweise das feste **Zeilen- und Spaltenmuster** des Sensors (Streuung 0,18 ADU bei M42): Auf dem
  geglätteten Himmel fiele es sonst auf.
- Die Längen gelten für 5490 Pixel Breite und werden umgerechnet (Live-Stack: halb so breit).
- XISF: Kopie der Datei mit ersetzten Bilddaten, Kopf und Maske bleiben. FITS – und XISF, die komprimiert sind –
  werden als FITS geschrieben.

**Gemessen** an M42 (24 × 15 s, WBPP): Schwankung des freien Himmels 2,43 → 0,016 ADU, Helligkeit von M42, Flammennebel
und IC 434 auf 0,1 ADU gleich. Alle acht Vorschläge saßen auf Nebeln oder hellen Sternen, keiner auf einem Dunstband.

**Grenze:** Sehr schwache, großflächige Nebel (z. B. Barnards Loop) sehen für das Modell aus wie Dunst. Wer sie
erwartet, kreist sie ein oder nimmt „nur Gradient“.

### Schritt 3: Fertig entwickeln

Für jeden Stapel der Sitzung (PixInsight- oder Siril-Ergebnis, Live-Stack), FITS oder XISF. Bei Dunst oder Stadtlicht vorher
[**Bänder/Gradient …**](#bänder-und-gradient-entfernen).

- **PixInsight** (`studio/pixinsight/6d-fertig.js`, ohne Oberfläche): GradientCorrection, BackgroundNeutralization,
  ColorCalibration, KI-Entrauschen (MLDenoise, nur mit Modell: auf dem Mac in `~/.config/6d-studio/modelle/`, auf dem
  Rechner in `<daten>/modelle/`), MultiscaleAdaptiveStretch, SCNR (Grünstich); speichert JPEG (Qualität 92) und
  16-Bit-TIFF als `<Stapel>_fertig-pi` daneben. Etwa 20 s für ein ganzes 6D-Bild, 9 s für einen Live-Stack (halbe Größe);
  mit Entrauschen auf dem M1 gut 2 min, auf dem Rechner 41 s.
- **Siril** entfernt Hintergrund und Gradient (`subsky`), den Grünstich (`rmgreen`), streckt automatisch (`autostretch`)
  und speichert JPEG und 16-Bit-TIFF als `<Stapel>_fertig` daneben. Etwa 4 s.
- Beim Stapel steht, womit er fertig entwickelt ist („fertig ✓ PixInsight, Siril“) – nur, wenn das fertige Bild neuer ist
  als der Stapel.
- Das fertige Bild öffnet sich gleich groß. **Öffnen …** gibt den Stapel an das gewählte Programm zur Feinarbeit.
- Der Hintergrund von PixInsight ist dunkler (MultiscaleAdaptiveStretch: 0,15) als der von Siril (`autostretch`: 0,25).

In der Gruppe „Ergebnisse“ geht „Fertig entwickeln“ auch über die Leiste: ein FITS oder XISF auswählen.

### Selbst in PixInsight bearbeiten

**Am bequemsten auf dem Mac:** in Schritt 3 beim Stapel auf **Öffnen …** klicken. Nimm den Stapel selbst (z. B.
`wbpp_24x15s.xisf`), nicht das TIFF – das ist schon fertig gestreckt.

#### Auf talos in PixInsight bearbeiten

Geht über die Bildschirmfreigabe. Stapel und TIFF von M42-Orion liegen dort in `/boot/6d-rechner/bearbeiten/M42-Orion/`.

```
# auf talos (ssh peter@192.168.0.144)
x11vnc -storepasswd DEIN_PASSWORT ~/.vnc-pass      # nur einmal, höchstens 8 Zeichen
Xvfb :5 -screen 0 1920x1080x24 -nolisten tcp &
DISPLAY=:5 /opt/PixInsight/bin/PixInsight.sh /boot/6d-rechner/bearbeiten/M42-Orion/wbpp_24x15s.xisf &
x11vnc -display :5 -localhost -rfbport 5905 -rfbauth ~/.vnc-pass -forever &

# auf dem Mac, in einem zweiten Terminal
ssh -f -N -L 5905:localhost:5905 peter@192.168.0.144 && open vnc://localhost:5905
```

- PixInsight startet so auf talos und erkennt die RTX 4090. Zuerst kommen zwei Hinweise zur Leistungsmessung, die du mit OK
  schließt. Dass sich das Bild danach von selbst öffnet, ist nicht geprüft; sonst geht es über File → Open.
- Meldet ssh `bind [::1]:5905: Address already in use`, läuft der Tunnel noch von vorher: `open vnc://localhost:5905` genügt.
- Kommt über den Tunnel keine Verbindung zustande, laufen auf talos Xvfb, PixInsight oder x11vnc nicht (mehr). Nachsehen:
  `pgrep -af "Xvfb|x11vnc|PixInsight"`.
- Speicherst du den Stapel auf talos unter gleichem Namen in der Sitzung des Rechners, überschreibt das Studio ihn nicht: Es
  bricht ab und meldet die neuere Fassung.

## 10. Rechner (talos)

Der Mac bleibt die Station an der Kamera (Aufnahme, Live-Stack, Bildverwaltung). Die schwere Arbeit – WBPP und „Fertig
entwickeln“ mit PixInsight – kann ein zweiter Rechner übernehmen: hier **talos**, ein Linux-PC mit RTX 4090 und 64 GB RAM im
Heimnetz. Auf ihm läuft **6D Rechner** (`rechner/6d-rechner.py`), ein kleiner Dienst ohne Oberfläche, nur Python; das Studio
schickt ihm die Rohbilder und holt die Ergebnisse zurück. Außerdem bewahrt er die
[gemeinsamen Masters](#gemeinsame-bibliothek-auf-dem-rechner) für die Live-Stacks aller Computer auf. Adresse im Heimnetz:
`http://192.168.0.144:8090`.

```
 Mac: 6D Studio                     Heimnetz oder Tailscale        PC: 6D Rechner (Python, systemd)
 ┌───────────────────────────┐   ─────────────────────────────▶  ┌──────────────────────────────────────┐
 │ Bilder → Sitzung          │   Rohbilder hoch (nur fehlende)   │ <daten>/sitzungen/<Sitzung>/         │
 │ „Nachbearbeiten mit       │   Auftrag: WBPP / Fertig entw.    │   Rohbilder/  wbpp/  wbpp_*.xisf     │
 │  Rechner“                 │   Fortschritt jede Sekunde        │ PixInsight -n --automation-mode      │
 │ pixinsight/wbpp_*.xisf  ◀─┼── Ergebnis zurück                 │   (Linux: in xvfb-run)               │
 │ Astro/Bibliothek/       ◀─┼─▶ Master-Bias und -Darks          │ <daten>/bibliothek/{bias,darks}/     │
 └───────────────────────────┘                                   └──────────────────────────────────────┘
```

### Was wo läuft

| Aufgabe | Mac (M1, 16 GB) | Rechner talos (Ryzen 5 5600X, 64 GB, RTX 4090) |
|---|---|---|
| Kamera: Livebild, Scharfstellen, Bulb, Serien, Download (WLAN oder Kabel) | nur hier | – |
| Live-Stack, Bildanalyse, Kalibrier-Bibliothek | nur hier | – |
| [Gemeinsame Master-Bias und -Darks](#gemeinsame-bibliothek-auf-dem-rechner) | legt neue ab, holt passende | bewahrt sie für alle Studios auf |
| Bildverwaltung: ansehen, Lights prüfen und auslesen, übernehmen, Export für WBPP | nur hier | – |
| Bänder und Gradient entfernen | nur hier, etwa 20 s | – |
| Vorab hochladen während der Serie | schickt alle 20 s | nimmt an |
| Stapeln mit WBPP (12 Lights, 20 Darks, 30 Bias) | 146 s | 106 s, vom Mac aus mit Hochladen 149 s |
| Stapeln mit Siril | 2,6 s je Light | – |
| Fertig entwickeln mit PixInsight (50-Light-Master) | 20 s, mit MLDenoise gut 2 min | mit MLDenoise 41 s vom Mac aus (Entrauschen 19 s) – nur bei freier Grafikkarte, sonst gut 6 min |
| Fertig entwickeln mit Siril | 4 s | – |
| Ergebnisse | immer hier, in `pixinsight/` der Sitzung | behält Rohbilder, Masters und Protokolle je Sitzung, bis man sie löscht |

Faustregel: Zu Hause **Rechner** wählen – vor allem fürs Fertig-Entwickeln mit Entrauschen und für große Sitzungen;
mit Vorab-Hochladen fällt das Hochladen weg. Unterwegs ohne Verbindung zu talos (Tailscale ist noch nicht
eingerichtet) **PixInsight** oder **Siril** auf dem Mac. Das Studio führt einen Auftrag zur Zeit aus – auch einer
auf dem Rechner belegt ihn, bis das Ergebnis zurück ist; Aufnahme und Live-Stack laufen davon unabhängig weiter.

### Was passiert

- **Auf dem Rechner stapeln:** Das Studio legt den Export für WBPP an (`pixinsight/Rohbilder/`, dieselben passenden
  Kalibrierbilder wie beim Stapeln auf dem Mac) und gleicht ihn mit dem Rechner ab: Fehlendes oder Geändertes (Größe
  oder Änderungszeit anders) geht hoch, was dort nicht mehr dazugehört (aussortiert, andere ISO), wird gelöscht. Dann
  läuft WBPP auf dem Rechner – derselbe Ablauf, dieselben Skripte wie auf dem Mac. Der Fortschritt erscheint im
  Studio wie sonst („Schritt 21/31: Lokal normalisieren · 12 Lights“). Das Master-Light kommt nach
  `pixinsight/wbpp_<n>x<Zeit>s.xisf`, die Zwischenbilder löscht der Rechner.
- **Auf dem Rechner entwickeln:** Der Stapel geht hoch, wenn er dort noch fehlt oder sich auf dem Mac geändert hat (ein
  WBPP-Ergebnis vom Rechner ist schon da und behält auf dem Mac seine Zeit). Ist die Fassung auf dem Rechner neuer –
  etwa dort von Hand bearbeitet –, bricht das Studio ab, statt sie zu überschreiben. PixInsight entwickelt ihn fertig
  (`6d-fertig.js`) – mit KI-Entrauschen auf der Grafikkarte, wenn ein MLDenoise-Modell bereitliegt
  ([Die Grafikkarte](#die-grafikkarte)) –, JPEG und 16-Bit-TIFF kommen neben den Stapel.
- **Vorab hochladen (wahlweise):** Alle 20 s schickt das Studio neue Rohbilder der laufenden Sitzungen zum Rechner –
  nur, was der Export auch nähme. Beim Stapeln fehlen dann nur noch die letzten Bilder. Während der Rechner an der
  Sitzung arbeitet, wartet das Vorab-Hochladen.
- **Ein Auftrag zur Zeit.** PixInsight nutzt ohnehin alle Kerne.

Die Übertragung läuft über HTTP durch den Dienst, nicht über rsync: eine Verbindung, keine SSH-Schlüssel,
Fortschritt im Studio, abgebrochene Dateien gehen beim nächsten Abgleich neu hoch (der Rechner schreibt erst in
`*.part` und benennt dann um). Über Tailscale ist sie verschlüsselt, im Heimnetz nicht – dort schützen der
Schlüssel und die Firewall ([Sicherheit](#sicherheit)).

### Rechner einrichten – im Studio

Einmal auf jedem Computer mit dem Studio: **Bilder** → eine Sitzung → in der Zeile „Nachbearbeiten mit“ **+ Rechner**, oder
**Rechner einrichten …** in der Karte „Kalibrier-Bibliothek“:
- **Adresse:** im Heimnetz `http://192.168.0.144:8090` (talos), über Tailscale `http://100.x.y.z:8090`;
- **Schlüssel:** Inhalt von `<daten>/token` auf dem PC (talos: `/boot/6d-rechner/token`);
- **Neue Rohbilder schon während der Serie hochladen** – wahlweise.

**Speichern und prüfen** zeigt, was der Rechner hat: PixInsight mit WBPP, Kerne, RAM, Grafikkarte, freien Platz.
Danach gibt es **Rechner** als drittes Programm neben PixInsight und Siril; die Zeile zeigt den Zustand
(„● pc-4090 · RTX 4090 · 1.2 TB frei · vorab oben: 34/36“). Die Karte „Kalibrier-Bibliothek“ listet die
[gemeinsamen Masters](#gemeinsame-bibliothek-auf-dem-rechner). Die Einstellungen liegen in
`~/.config/6d-studio/rechner.json` (nur für den Besitzer lesbar). Der Schlüssel geht nie an die Oberfläche zurück.

### Rechner einrichten – Linux-PC

So eingerichtet am 23.11.2026 auf „talos“ (Ubuntu 24.04.5, Ryzen 5 5600X, 64 GB, RTX 4090) – über SSH vom Mac aus.

1. **Ubuntu 24.04** mit SSH; der Mac meldet sich mit Schlüssel an (`ssh-copy-id -i ~/.ssh/id_ed25519.pub
   peter@<pc>`). Mit Passphrase am Schlüssel: `ssh -o UseKeychain=yes …` nimmt sie aus dem Schlüsselbund.
2. **NVIDIA-Treiber:** `sudo ubuntu-drivers install`, neu starten, `nvidia-smi` zeigt die Karte (auf talos schon da:
   595.99, CUDA 13.2).
3. **Pakete:** `sudo apt install -y xvfb x11vnc apt-file`.
4. **PixInsight für Linux** (GPU-Ausgabe, `PI-linux-x64-gpu-1.9.6-….tar.xz`, 2 GB) aus dem Softwareverteilungssystem
   von PixInsight laden, auf den PC kopieren, entpacken und installieren – der Installer kennt nur `/opt/PixInsight`:
   ```
   mkdir -p ~/pi-setup && tar -xf PI-linux-x64-gpu-*.tar.xz -C ~/pi-setup && cd ~/pi-setup && sudo ./installer -y
   ```
   Die GPU-Ausgabe bringt CUDA 12.6 und cuDNN 9.10 mit; auf talos fehlte keine Bibliothek (Prüfung:
   `LD_LIBRARY_PATH=/opt/PixInsight/bin/lib ldd /opt/PixInsight/bin/PixInsight | grep "not found"`). Die Lizenz gilt
   für alle eigenen Rechner (EULA §5).
5. **Lizenz eintragen** – einmal mit Oberfläche, auch ohne Bildschirm am PC: PixInsight auf einem virtuellen
   Bildschirm, dazu ein VNC-Server nur auf dem PC selbst, ein SSH-Tunnel und die Bildschirmfreigabe des Macs:
   ```
   # PC
   x11vnc -storepasswd <Einmalpasswort> ~/.vnc-pass
   Xvfb :5 -screen 0 1600x1000x24 -nolisten tcp &
   DISPLAY=:5 /opt/PixInsight/bin/PixInsight.sh &
   x11vnc -display :5 -localhost -rfbport 5905 -rfbauth ~/.vnc-pass -forever &
   # Mac
   ssh -N -L 5905:localhost:5905 peter@<pc> &   open vnc://localhost:5905
   ```
   Lizenz eintragen, PixInsight beenden, VNC, Xvfb und Tunnel beenden. Die Lizenz liegt danach in
   `~/.PixInsight/PixInsightLicense` – der Dienst muss unter demselben Benutzer laufen.
6. **Test ohne Bildschirm:** ein Skript mit `-r=` starten (ohne `-r` beendet `--force-exit` PixInsight nicht):
   `xvfb-run -a /opt/PixInsight/bin/PixInsight.sh -n --automation-mode -r=<test.js> --force-exit` – auf talos nach 7 s
   wieder zu.
7. **Daten auf die schnelle SSD:** WBPP schreibt je Light der 6D etwa 650 MB Zwischenbilder. Auf talos liegt `/` auf
   einer Festplatte (7200 U/min), die NVMe-SSD ist als `/boot` eingehängt – deshalb die Daten in `/boot/6d-rechner`
   (`sudo mkdir /boot/6d-rechner && sudo chown peter: /boot/6d-rechner`).
8. **6D Studio auf den PC:** `git clone https://github.com/peterb42/6D-Studio.git ~/6D-Studio` – der Dienst braucht
   nur Python 3.9 oder neuer, keine weiteren Pakete.
9. **Dienst** (systemd-Dienst des Benutzers), Adresse im Heimnetz und Datenordner als Zusatzdateien:
   ```
   mkdir -p ~/.config/systemd/user/6d-rechner.service.d
   cp ~/6D-Studio/rechner/6d-rechner.service ~/.config/systemd/user/
   printf "[Service]\nEnvironment=RECHNER_ADRESSE=192.168.0.144\n" > ~/.config/systemd/user/6d-rechner.service.d/adresse.conf
   printf "[Service]\nExecStart=\nExecStart=/usr/bin/python3 %%h/6D-Studio/rechner/6d-rechner.py --daten /boot/6d-rechner\n" \
     > ~/.config/systemd/user/6d-rechner.service.d/daten.conf
   systemctl --user daemon-reload && systemctl --user enable --now 6d-rechner
   sudo loginctl enable-linger $USER
   sudo ufw allow from 192.168.0.0/24 to any port 8090 proto tcp
   journalctl --user -u 6d-rechner -f
   ```
   Der Schlüssel steht in `/boot/6d-rechner/token`.
10. **Unterwegs (später):** Tailscale auf PC und Mac
    ([tailscale.com/download/linux](https://tailscale.com/download/linux), `sudo tailscale up`, auf dem Mac die App) und
    `RECHNER_ADRESSE` auf die Tailscale-Adresse (100.x.y.z) – oder `auto`.

**Einstellungen des Dienstes** (Aufruf oder Umgebung):

| Angabe | Umgebung | Vorgabe |
|---|---|---|
| `--daten` | `RECHNER_DATEN` | `~/6d-rechner` (Sitzungen, gemeinsame Masters, Schlüssel) |
| `--port` | `RECHNER_PORT` | 8090 |
| `--adresse` | `RECHNER_ADRESSE` | `auto`: die Tailscale-Adresse (wartet beim Hochfahren bis 60 s darauf), sonst 127.0.0.1 |
| `--pixinsight` | `RECHNER_PIXINSIGHT` | Linux `/opt/PixInsight/bin/PixInsight.sh`, Mac aus `/Applications` |
| `--name` | – | Rechnername |
| Schlüssel | `RECHNER_TOKEN` | `<daten>/token`, beim ersten Start erzeugt |

Ein Mac (z. B. ein Mac mini mit PixInsight) geht genauso – dort ohne Xvfb.

### Rechner aktualisieren

Nach Änderungen am Code – erst committen und pushen, dann auf dem PC:
```
cd ~/6D-Studio && git pull && systemctl --user restart 6d-rechner
journalctl --user -u 6d-rechner -n 5 -o cat     # PixInsight, Grafikkarte, Datenordner, Modell
```
- Den Python-Teil lädt der Dienst beim Start, die PixInsight-Skripte (`studio/pixinsight/`) bei jedem Auftrag.
  Nicht während eines Auftrags neu starten – er ginge verloren.
- Ein neues MLDenoise-Modell braucht keinen Neustart: nach `<daten>/modelle/` kopieren (talos:
  `scp MLDenoise_v43.xmlm peter@192.168.0.144:/boot/6d-rechner/modelle/`); der Dienst nimmt bei jedem Auftrag das
  neueste. Auf dem Mac liegt es in `~/.config/6d-studio/modelle/`.
- Meldet die Karte „Kalibrier-Bibliothek“, der Dienst sei noch die vorige Fassung, fehlt genau dieses Update.

### Datenmengen

Eine CR2 der 6D hat rund 20 MB (Beispielsitzung: 62 Rohbilder = 1,2 GB).

| Verbindung | etwa | 1,2 GB | ein Light |
|---|---|---|---|
| zu Hause, Kabel (1 Gbit/s) | 110 MB/s | 11 s | 0,2 s |
| zu Hause, WLAN | 20–40 MB/s | 30–60 s | 1 s |
| Mobilfunk-Upload (20 Mbit/s) | 2,5 MB/s | 8 min | 8 s |

Unterwegs lohnt das Vorab-Hochladen bei längeren Belichtungen (ein Light je Minute: 0,3 MB/s). Bei Serien mit
3-s-Bildern fällt mehr an, als Mobilfunk schafft – dann zu Hause stapeln. Ist der Mac per WLAN mit der Kamera
verbunden, braucht er fürs Internet einen zweiten Weg (iPhone per USB, Ethernet-Adapter).

### Die Grafikkarte

WBPP rechnet mit dem Prozessor – dort hilft der PC mit RAM und schneller SSD. Die RTX 4090 nutzt **MLDenoise**
(PixInsight 1.9.6, KI-Entrauschen mit ONNX Runtime und CUDA):

- **Modell:** Datei `MLDenoise_v42.xmlm` (596 MB) aus dem Softwareverteilungssystem von PixInsight – sie gehört nicht
  zu PixInsight selbst. Auf dem Rechner in `<daten>/modelle/` legen (talos: `/boot/6d-rechner/modelle/`); der Dienst
  nimmt das neueste (höchste Version im Namen) und meldet es in `/api/status` (`mldenoise`) und beim Start.
- **Im Ablauf:** „Auf dem Rechner entwickeln“ entrauscht das lineare Bild nach der Farbkalibrierung, vor dem
  Strecken. Auf diesem Mac nur, wenn ein Modell in `~/.config/6d-studio/modelle/` liegt (dort ~2 min).
- **Gemessen** an einem 50-Light-Master der 6D (5450×3547, RGB):

  | Wo | Zeit |
  |---|---|
  | RTX 4090 (CUDA) | 18,6 s (erster Lauf mit Laden des Modells 23 s), 2,5 GB Grafikspeicher |
  | M1, CoreML | 109 s |
  | Ryzen 5 5600X, nur CPU | 345 s |

  Rauschen im Himmelshintergrund (MAD, grün, linear): 1,4 → 0,4. RTX 4090 und M1 liefern dasselbe Ergebnis.
  „Auf dem Rechner entwickeln“ vom Mac aus, mit Hochladen des Masters: 41 s.
- **Grafikspeicher:** MLDenoise braucht etwa 2,5 GB. Belegt ein anderes Programm die Karte (auf talos der
  Sprachmodell-Server `ninfer-serve` mit 22,6 von 24 GB), rechnet PixInsight **stillschweigend auf dem Prozessor**:
  gemessen 25.11.2026 370 s statt 19 s, Ergebnis gleich, keine Warnung. Für die Grafikkarte den Server während der
  Bearbeitung anhalten. Scheitert MLDenoise ganz, wird ohne Entrauschen fertig entwickelt, mit Warnung im Auftrag.
- **RC-Astro** (BlurXTerminator, NoiseXTerminator, StarXTerminator) ginge auf Linux nur in PixInsight mit
  TensorFlow und CUDA – siehe [RC-Astro FAQ](https://www.rc-astro.com/frequently-asked-questions/); nicht eingerichtet
  (keine Lizenz).

### Platz und Aufräumen

- Pro Sitzung bleiben auf dem PC die Rohbilder (für einen neuen Lauf), die Ergebnisse, die Masters des letzten Laufs
  (`wbpp/master/`) und die Protokolle (`wbpp/logs/`). Zwischenbilder löscht der Dienst nach jedem Lauf, auch nach
  einem Absturz; vor jedem Lauf leert er `wbpp/` bis auf die Protokolle (WBPP überschreibt keine Masters, sondern
  legt `_(1)`-Kopien daneben).
- Ganze Sitzungen löschen: `rm -r <daten>/sitzungen/<Ablage>_<Sitzung>` (talos: `/boot/6d-rechner/…`) oder
  `DELETE /api/sessions/<Sitzung>`.
- Gemeinsame Masters (`<daten>/bibliothek/`, je 80 MB) bleiben, bis man sie im Studio mit ✕ oder von Hand löscht.

### Sicherheit

- Der Dienst hört von sich aus nur auf der Tailscale-Adresse (sonst nur auf 127.0.0.1). Im Heimnetz (talos:
  `RECHNER_ADRESSE=192.168.0.144`) lässt die Firewall nur das eigene Netz an Port 8090 (`ufw allow from
  192.168.0.0/24 …`). Den Port nicht im Router freigeben.
- Jede Anfrage braucht den Schlüssel (`Authorization: Bearer …`, Vergleich in konstanter Zeit). Pfade bleiben im
  Sitzungsordner (`..`, versteckte und leere Teile werden abgelehnt). In die gemeinsame Bibliothek kommen nur vollständige
  FITS-Bilder, nur nach `bias/` und `darks/`.
- HTTP selbst ist unverschlüsselt – die Verschlüsselung macht Tailscale (WireGuard).

### Schnittstelle des Rechners

| Anfrage | Zweck |
|---|---|
| `GET /api/status` | Name, PixInsight, WBPP, Kerne, RAM, Grafikkarte, freier Platz, laufender Auftrag |
| `GET /api/sessions/<S>/files` | Dateien der Sitzung mit Größe und Zeit |
| `PUT /api/sessions/<S>/files/<Pfad>` | Datei hochladen (`X-Mtime` setzt die Änderungszeit) |
| `GET /api/sessions/<S>/files/<Pfad>` | Datei laden (`X-Mtime`: ihre Änderungszeit) |
| `DELETE /api/sessions/<S>/files/<Pfad>`, `DELETE /api/sessions/<S>` | Datei bzw. Sitzung löschen |
| `GET /api/library` | gemeinsame Masters mit ISO, Zeit, Temperatur, Anzahl, Datum … (aus den FITS-Köpfen) |
| `PUT`, `GET`, `DELETE /api/library/<bias oder darks>/<Name>.fits` | Master ablegen, holen, löschen |
| `POST /api/jobs` `{"kind": "wbpp", "session": S}` | WBPP über `Rohbilder/` |
| `POST /api/jobs` `{"kind": "finish", "session": S, "rel": Pfad}` | fertig entwickeln |
| `GET /api/jobs/<id>` | Fortschritt: `steps`, `index`, `step`, `detail`, `warnings`, `result`, `error` |

## 11. PixInsight, Siril und andere Programme

### Der übliche Ablauf und die Programme

Astroaufnahmen werden in zwei Stufen bearbeitet:

1. **Vorverarbeitung** – Kalibrieren (Bias, Darks, Flats), Debayern, Ausrichten, Stapeln (Integration). Ergebnis:
   ein lineares, rauscharmes Bild (FITS/XISF). Das macht der Live-Stack schon grob, für das Endbild aber besser
   Siril, PixInsight (WBPP) oder Astro Pixel Processor – mit Ausreißerverwerfung und Gewichtung.
2. **Nachbearbeitung** – Hintergrund/Gradienten entfernen, Farbkalibrierung, Entrauschen, Strecken (nichtlinear),
   Sterne verkleinern oder getrennt bearbeiten, Feinschliff.

| Programm | Mac | Kosten | Wofür | Anbindung in 6D Studio |
|---|---|---|---|---|
| **Siril** | ja | frei | Komplett: Kalibrieren, Stapeln, Hintergrund, Farbe, Strecken; per Skript ohne Oberfläche (`siril-cli`) | Arbeitsordner + Skript, auf Knopfdruck ausführen; „Öffnen mit“ |
| **PixInsight** | ja | Lizenz | Profi-Werkzeug; Vorverarbeitung mit dem Skript WBPP (Weighted Batch Preprocessing) | WBPP ohne Oberfläche auf Knopfdruck, Fertig entwickeln mit eigenem Skript (mit MLDenoise) – auf dem Mac oder dem Rechner; WBPP-Ordner mit Light/Dark/Flat/Bias + Listen; „Öffnen mit“ |
| **GraXpert** | ja | frei | Gradienten entfernen und KI-Entrauschen gestapelter Bilder; auch per Kommandozeile | „Öffnen mit“ (FITS, XISF, TIFF, PNG) |
| **Starry Landscape Stacker** | nur Mac | App Store | Milchstraße mit Vordergrund: Himmel ausrichten, Landschaft scharf lassen | „Öffnen mit“ für die JPEGs (laut älterer Quelle kein RAW) |
| **Astro Pixel Processor** | ja | Lizenz | Stapeln, Mosaike, Lichtverschmutzung | „Öffnen mit“ |
| **StarTools** | ja | Lizenz | Nachbearbeitung gestapelter Bilder | „Öffnen mit“ |
| **Affinity Photo / Photoshop** | ja | Lizenz | Bildbearbeitung nach dem Stapeln; Affinity mit eigener Astro-Stapel-Ansicht | „Öffnen mit“ |
| Sequator, DeepSkyStacker | nein (Windows) | frei | Stapeln (Sequator: Landschaft, DSS: Deep Sky) | – |

Für die Milchstraße über der Tenne (Weitwinkel, Vordergrund) passt Starry Landscape Stacker; für Deep-Sky-Felder
Siril oder PixInsight. Gradienten (Horizont, Lichtverschmutzung) entfernt GraXpert am gestapelten Bild.

### Was WBPP erwartet

Nachgelesen im Quelltext von WBPP, der mit PixInsight 1.9.6 ausgeliefert wird
(`/Applications/PixInsight/src/scripts/BatchPreprocessing/`):

- **Bildtyp:** zuerst der FITS-Schlüssel `IMAGETYP` (`bias`, `dark`, `darkflat`/`flatdark` → Dark, `flat`, `light`,
  mit „master“ davor als Master), `BPP-Helper.js`. Fehlt er – wie bei CR2 –, nimmt WBPP den Typ aus dem **Pfad**:
  `BIAS`, `DARK(S)`, `FLAT(S)`, `LIGHT(S)` zählen nur als eigenes Wort (`_BIAS_`, `/lights/`), und **das letzte
  im Pfad gewinnt** (`getImageTypeFromPath`). Ohne Treffer nimmt WBPP ein Light an.
  Folge für unsere Namen: `DARKFLAT_…` und `darkflats/` erkennt WBPP nicht, `biases/` auch nicht (nur `BIAS`), und
  ein Objekt namens „Flats“ würde den Typ überschreiben.
- **Belichtungszeit** liest WBPP aus dem Pfad nur, wenn die Metadaten keine haben (`BPP-StackEngine.js`).
- **Masters** nimmt WBPP nur als **XISF** – FITS-Masters werden abgelehnt („master calibration files must be in
  XISF format“). Unsere Bibliothek ist FITS; für WBPP gibt 6D Studio deshalb die **Rohbilder** weiter, WBPP baut
  die Masters selbst.
- **Dark-Flats** sind für WBPP Darks; es ordnet sie über die Belichtungszeit den Flats zu.

### PixInsight ohne Oberfläche

Nachgelesen in `doc/docs/CommandLineInterface` und im WBPP-Quelltext (`BPP-Main.js`, `BPP-Automation.js`,
`BPP-OperationQueue.js`, `examples/event-script-example.js`), dann ausprobiert:

- **Aufruf:** `PixInsight -n --automation-mode --no-focus-stealing -r=<Skript>,<Arg>,<Arg> --force-exit`
  (macOS: `PixInsight.app/Contents/MacOS/PixInsight`, Linux: `/opt/PixInsight/bin/PixInsight.sh`). `-n` startet
  eine neue Instanz – eine offene PixInsight-Oberfläche stört nicht. Die Argumente nach dem Skript kommen am Komma
  getrennt in `jsArguments`; ein Pfad darf deshalb kein Komma enthalten.
- **WBPP:** `-r=…/BatchPreprocessing/WBPP.js,automationMode=true,dir=<Ordner>,outputDirectory=<Ordner>,…`.
  `dir=` liest rekursiv. Weitere Werte als `name=wert` (Liste: `BPP-Automation.js`, `printAutomationHelp`).
  Im Automatikbetrieb liest WBPP die Einstellungen seiner Oberfläche **nicht** – es gelten die Voreinstellungen
  (Gewichtung PSF Signal, lokale Normalisierung, Autocrop, Debayer-Muster aus der RAW).
- **Fortschritt:** Ein **Ereignisskript** (`usePipelineScript=true,pipelineScriptFile=…`) ruft WBPP vor und nach
  jedem Schritt auf. `cout(…)` schreibt auf die Standardausgabe von PixInsight (die Konsole in PixInsight sieht
  das nicht) – so liest das Studio den Fortschritt: `studio/pixinsight/6d-wbpp-ereignisse.js`. Ein Fehler im
  Ereignisskript hält WBPP nicht an.
- **Rückgabewert** ist auch nach einem Fehler im Skript 0. Ob es geklappt hat, sagen die Ereigniszeilen und die
  Ausgabedateien; bricht WBPP vor dem Lauf ab (Prüfung), steht der Grund in `<Ausgabe>/logs/*.log`
  („*** Error“).
- **Astrometrie** (`platesolve`) braucht die Gaia-Datenbank von PixInsight. Ohne sie schlägt der Schritt fehl
  (WBPP fragt dann einen Online-Katalog mit Koordinaten 0/0) – das Studio schaltet sie deshalb aus
  (`platesolve=false`). Ohne Astrometrie gibt es auch keine SPCC-Farbkalibrierung.
- **Ausgabe:** `master/` (Masters, `masterLight_…_RGB.xisf` mit Ausreißerkarten und `…_autocrop.xisf`
  beschnitten), `calibrated/`, `debayered/`, `registered/` (je Light der 6D zusammen etwa 650 MB), `logs/`
  (Protokoll, SmartReport). Autocrop braucht die Ausreißerkarten, ihr Ausschalten wird ignoriert.
- **XISF** der Masters: unkomprimiert, planar, Float32 0…1, die FITS-Schlüssel stehen im XML-Kopf (`IMAGETYP`,
  `EXPTIME`, `ISOSPEED`, `CCD-TEMP`, `DATE-OBS`, `BAYERPAT`, …); dahinter ein zweites Bild (Maske vom Beschneiden).
  Die Zahl der gestapelten Lights steht nicht im Kopf.
- **FITS:** PixInsight beachtet `ROWORDER` beim Lesen (unsere Live-Stacks stehen richtig) und schreibt selbst
  `ROWORDER = 'TOP-DOWN'`. Gleitkomma-FITS außerhalb 0…1 skaliert es beim Öffnen auf 0…1 (Minimum…Maximum).
- **Siril 1.4.5 liest XISF** (mit libXISF gebaut) – richtig herum, geprüft an den Plejaden und einem Staubkorn.
- **Prozesse für das Fertig-Entwickeln** (Standardwerte aus `toSource()`): GradientCorrection (ohne Proben, für
  lineare Bilder), BackgroundNeutralization, ColorCalibration (Weiß aus den Sternen des ganzen Bilds),
  MultiscaleAdaptiveStretch (neu in 1.9.6, Hintergrund 0,15, ohne Bereich = ganzes Bild), SCNR.
- **MLDenoise** (MachineLearning-Modul, ONNX Runtime) braucht eine Modelldatei, die nicht zu PixInsight gehört:
  `MLDenoise_v42.xmlm` (596 MB) aus dem Softwareverteilungssystem von PixInsight. `6d-fertig.js` nimmt sie als
  drittes Argument (`new MLDenoise; modelPath = …`) und entrauscht das lineare Bild nach ColorCalibration, vor dem
  Strecken. Rechnet auf dem M1 mit CoreML (109 s für ein ganzes 6D-Bild), unter Linux mit CUDA (RTX 4090: 19 s).
  Ist der Grafikspeicher belegt, rechnet es ohne Meldung auf dem Prozessor (Ryzen 5 5600X: ~6 min). Schlägt es
  ganz fehl, meldet das Skript eine Warnung und entwickelt ohne Entrauschen fertig.

### Was Siril erwartet

- Die mitgelieferten Skripte (`OSC_Preprocessing.ssf` für Farbkameras/DSLR) erwarten im Arbeitsordner `lights`,
  `darks`, `flats`, `biases` – genau die Ordner der Serien von 6D Studio. Ablauf: Bias stapeln → Flats mit Bias
  kalibrieren und mit `-norm=mul` stapeln → Darks stapeln → Lights kalibrieren (`-cc=dark -cfa -equalize_cfa
  -debayer`) → `register` → `stack … -norm=addscale -output_norm -rgb_equal`.
- `convert` nimmt **alle** Bilder eines Ordners – liegen RAW und JPEG zusammen (RAW+JPEG an der Kamera), mischt es
  sie. Deshalb ein eigener Arbeitsordner nur mit RAWs.
- Ohne Oberfläche: `siril-cli -d <Arbeitsordner> -s <Skript>` (Handbuchseite Siril 1.4.4: `-d` setzt den
  Arbeitsordner, `-s` führt ein Skript ohne Oberfläche aus).
- Siril liest unsere FITS-Masters direkt (32 Bit, Werte 0…1 = ADU/65535). Der Master-Dark enthält den Offset (wie
  Sirils eigener `dark_stacked`), der Master-Flat ist ohne Offset (wie `pp_flat_stacked`).

### Ordner für PixInsight

`<Sitzung>/pixinsight/`:

```
pixinsight/
  Rohbilder/                Ziel für „+ Directory“ in WBPP
    Light/  TenneMilkyway_20261119-001437_ISO800_3s_f4_0001_LIGHT.CR2   …
    Dark/   …_DARK.CR2      (Darks und Dark-Flats)
    Flat/   …_FLAT.CR2
    Bias/   …_BIAS.CR2
    lights.txt darks.txt flats.txt biases.txt darkflats.txt   Originalpfade, einer je Zeile
    bilder.csv              Typ, Datei, Zeit, ISO, Belichtung, Temperatur, Blende, Brennweite, Objektiv, Herkunft
  wbpp/                     Arbeitsordner von WBPP, wenn das Studio stapelt
    master/                 Masters (Bias, Dark, Flat) als XISF
    logs/                   Protokoll, SmartReport
  wbpp_12x3.2s.xisf         Ergebnis von WBPP (beschnittenes Master-Light)
  wbpp_12x3.2s_fertig-pi.jpg / .tif   mit PixInsight fertig entwickelt (Siril: _fertig)
  LIESMICH.txt              Schritte in WBPP, Ordner, was enthalten ist
```

- Die Dateien sind **harte Verknüpfungen** – kein zusätzlicher Platz, Originale bleiben, wo sie sind.
- Der Typ steht als **letztes Wort** im Namen. So erkennt WBPP ihn sicher, auch bei „DARKFLAT“ oder einem Objekt
  „Flats“ (die Tests prüfen jeden Namen mit der WBPP-Regel, nach Python übertragen).
- **Nur passende Kalibrierbilder**, nach den Regeln der [Kalibrier-Bibliothek](#was-zu-welchen-lights-passt) und aus allen
  Sitzungen. Was aus der eigenen Sitzung draußen bleibt, steht in `LIESMICH.txt`.
- Heißen Bilder aus zwei Sitzungen gleich (`IMG_0001`), bekommt eines einen Zusatz im Namen.
- Ein neuer Export ersetzt `Rohbilder/` und `LIESMICH.txt`; Ergebnisse und `wbpp/` bleiben. Einen Ordner
  gleichen Namens, der nicht von 6D Studio stammt, rührt er nicht an.

Von Hand in WBPP: **+ Directory** → `pixinsight/Rohbilder` wählen (nicht `pixinsight/` – dort liegen auch
Ergebnisse und Masters), bei den Lights „CFA images“ an, **Run**.

### Ordner für Siril

`<Sitzung>/siril/`:

- `lights/ darks/ flats/ biases/ darkflats/` mit den passenden RAWs (verknüpft, ohne JPEGs) und
  `vorverarbeitung.ssf`. Das Skript folgt `OSC_Preprocessing.ssf` aus Siril 1.4 (`requires 1.3.4`, `-32b`); vor
  jedem Schritt steht `# >> <Schritt>` für die Fortschrittsanzeige.
- **Fehlende Kalibrierbilder:**
  - Mit Dark-Flats werden die Flats mit ihnen statt mit dem Bias kalibriert.
  - Gibt es von einem passenden Satz nur noch den Master, nimmt das Skript ihn (FITS, Siril liest ihn direkt).
  - Fehlen Bias und Dark ganz, dient der Schwarzwert als Offset (`-bias="=2047"`).
- Frühere Ergebnisse (`ergebnis_*.fit`) bleiben beim Neuanlegen erhalten.
- Aufruf ohne Studio: `siril-cli -d <Sitzung>/siril -s vorverarbeitung.ssf`.

### FITS von unten nach oben

Siril liest RAWs Zeile für Zeile **von unten** ein (`image_formats_libraries.c`, `for row = height-1 … 0`) und
dreht FITS beim Laden nicht – `ROWORDER` ist für Siril nur eine Angabe. 6D Studio schrieb FITS bis 19.11.2026
von oben (`ROWORDER = TOP-DOWN`): In Siril standen Live-Stacks deshalb auf dem Kopf, und ein Master aus der
Bibliothek hätte gespiegelt über den Lights gelegen (Hotpixel und Staub an der falschen Stelle).

- **Jetzt:** Daten von unten, `ROWORDER = BOTTOM-UP`, `BAYERPAT` wie von oben gesehen – genau Sirils Standard.
  Geprüft mit Siril 1.4.5: Ein Dark, mit 6D Studio geschrieben, liegt Pixel für Pixel wie Sirils eigene
  Umwandlung desselben CR2.
- **Ältere Dateien** liest 6D Studio weiter richtig. Bevor Siril sie benutzt (Master im Skript, Live-Stack beim
  Fertig-Entwickeln), dreht das Studio sie an Ort und Stelle (`imaging.to_bottom_up`). Kopf und Werte bleiben
  dabei gleich.

## 12. Kommandozeile

`6d-fernsteuerung <befehl>` – läuft das Studio (immer bei WLAN), gehen die gphoto2-Befehle durch das Studio
(ptpip:127.0.0.1), auch am Kabel; ohne Studio spricht gphoto2 am Kabel direkt mit der Kamera.

| Befehl | Funktion |
|---|---|
| `studio` | Studio starten und die Oberfläche öffnen – über WLAN oder am Kabel, je nach Verbindungsart |
| `stop` | Studio beenden (danach an der Kamera die Fernsteuerung neu starten) |
| `wlan [ip]` | Auf WLAN umschalten: Kamera im Netz suchen (oder die IP nehmen), Studio starten bzw. umschalten |
| `usb` | Auf das USB-Kabel umschalten; ein laufendes Studio wechselt mit |
| `status` | Verbindungsart, Studio, Anmeldung der Kamera |
| `check`, `settings` | Kamera-Infos bzw. ISO, Blende, Zeit, Weißabgleich, Bildqualität, Akku |
| `options <name>`, `set <name> <wert>` | Mögliche Werte einer Einstellung bzw. ändern, z. B. `set iso 800` |
| `shoot`, `tether` | Ein Foto auslösen und laden bzw. jedes an der Kamera ausgelöste Foto laden |
| `liveview`, `preview` | Livebild in einem Fenster (ffplay) bzw. ein einzelnes Livebild |
| `shell` | Interaktive gphoto2-Shell |
| `sim [optionen]`, `sim-cmd <befehl>`, `sim-stop` | Simulierte 6D – siehe [Simulator](#14-simulator) |

## 13. Ordner und Dateien

| Pfad | Inhalt |
|---|---|
| `~/Pictures/6D-Tethering/` | Einzelbilder (`IMG_xxxx.CR2/.JPG`), Vorschauen in `.vorschau/` (Bildverwaltung: `.vorschau/thumbs/`, Messwerte der Optik: `.vorschau/lichtabfall/`) |
| `…/Astro/<Nacht>_<Objekt>/` | Serien (`lights/`, `darks/`, `biases/`, `flats/`, `darkflats/`), `serie.csv`, `livestack/` |
| `…/Astro/<Nacht>_<Objekt>/verworfen/` | aussortierte Bilder, je Ordner |
| `…/Astro/<Nacht>_<Objekt>/.pruefung.json`, `.himmel.json` | Ergebnis der Lights-Prüfung und Auslese; Bereiche und Stufe von „Bänder/Gradient“ |
| `…/Astro/<Nacht>_<Objekt>/pixinsight/` | `Rohbilder/` für WBPP (Verknüpfungen, Listen, `bilder.csv`), `wbpp/` (Masters, Protokolle), Ergebnisse `wbpp_*.xisf` |
| `…/Astro/<Nacht>_<Objekt>/siril/` | Siril-Arbeitsordner mit Skript und Ergebnissen |
| `…/Astro/Bibliothek/` | Masters: Bias, Darks, Flats, Dark-Flats (FITS); `einstellungen.json`: erlaubte Temperaturabweichung der Darks |
| `…/Simulator/` | Fotos des Simulators |
| `~/.gphoto/6d-proxy.log` | Protokoll des Studios |
| `~/.gphoto/6d-verbindung`, `~/.gphoto/6d-wlan-ip` | Verbindungsart (`usb` oder `wlan`) und Kamera-IP – Studio und `6d-fernsteuerung` |
| `~/.config/6d-studio/rechner.json` | Adresse und Schlüssel des Rechners, Vorab-Hochladen (nur für den Besitzer lesbar) |
| `~/.config/6d-studio/modelle/` | MLDenoise-Modell (`*.xmlm`) für das Fertig-Entwickeln mit PixInsight auf dem Mac (`MODEL_DIR`) |
| Rechner: `<daten>/` (talos: `/boot/6d-rechner/`, Vorgabe `~/6d-rechner/`) | 6D Rechner: `token` (Schlüssel), `sitzungen/<Ablage>_<Sitzung>/` wie `pixinsight/`, `bibliothek/{bias,darks}/` (gemeinsame Masters), `modelle/` (MLDenoise) |

## 14. Simulator

### Simulator starten

```bash
6d-fernsteuerung sim
```

startet eine simulierte 6D und ein zweites Studio unter <http://127.0.0.1:8067> – parallel zum echten Studio
(Ports 15741/15742/8067, Fotos nach `~/Pictures/6D-Tethering/Simulator`). Beenden: `6d-fernsteuerung sim-stop`.

Der Simulator verhält sich wie die echte 6D: Anmeldung dauert 4 s, nach CloseSession wird alles abgelehnt,
ohne Abfragen trennt sie nach 30 s, Download mit 1 MB/s. Das Livebild zeigt einen Sternenhimmel, der auf
Lupe und Fokusantrieb reagiert – ideal zum Testen der Schärfe-Anzeige. Optionen: `sim/sim6d.py --help`
(z. B. `--mode M`, `--apo 60` für die Abschaltautomatik, `--reject` für abgelehnte Kopplung).

Für Live-Stack und Bibliothek: `6d-fernsteuerung sim --raw --sky-speed 60 --focus 0`. Dann gibt es je Aufnahme
ein RAW mit echten Sensordaten:
- Offset und Rauschen,
- Hotpixel abhängig von Temperatur und ISO,
- Vignettierung (Ecken −30 %) und der Schatten eines Staubkorns,
- Sterne, die sich 60× schneller um den Pol drehen,
- Blende, Brennweite und Objektiv im EXIF.

Für Darks und Bias: `6d-fernsteuerung sim-cmd cap on` (Objektivdeckel), `sim-cmd temp 20` (Umgebungstemperatur),
`sim-cmd mode M`. Für Flats: `sim-cmd mode Av` und `sim-cmd panel on` (Leuchtfläche vor dem Objektiv; Av belichtet
sie auf 40 %).

In VS Code mit Haltepunkten in beiden: Startkonfiguration **„Simulator + Studio (Debug)“**. Im Terminal des
Simulators lässt er sich steuern: `mode M`, `drop` (WLAN-Abbruch), `freeze`/`wake`, `focus 0`, `status`.

### Was der Simulator nachbildet

Mit `--raw` erzeugt er RAWs (DNG-Inhalt mit Endung .CR2, 1368 × 912, mit Blende, Brennweite und Objektiv im EXIF):
- Offset und Spaltenmuster, Ausleserauschen.
- Hotpixel: Das Wärmesignal verdoppelt sich alle 6 °C und wächst mit ISO und Zeit; die Kamera erwärmt sich beim Belichten.
- Ein Objektiv mit Vignettierung (Ecken −30 %) und dem ringförmigen Schatten eines Staubkorns.
- Lichtverschmutzung und Sterne, die sich um den Himmelspol drehen (mit `--sky-speed 60` 60× schneller).
- Im Modus Av belichtet er die Leuchtfläche automatisch auf 40 %.

Wo das Verhalten der echten 6D **offen** ist, folgt er den Annahmen des Studios – Tests gegen den Simulator beweisen dort nur,
dass Studio und Simulator zusammenpassen:
- `ZoomPosition(x, y)` = linke obere Ecke des Lupen-Ausschnitts im Koordinatensystem 5472×3648.
- `DriveLens`: Schritte 1/8/40 „Fokuseinheiten“; Schärfe bei Abstand 0.

Gegen die echte Kamera prüfen und in [Kapitel 16](#16-protokoll-der-eos-6d) eintragen, sobald getestet.

## 15. Entwickeln

### Installieren

Einmalig eine venv anlegen – mit numpy und rawpy für den Live-Stack (`requirements.txt`) und ruff zum Prüfen –, dann die
Befehle verlinken:

```bash
/opt/homebrew/bin/python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
./install.sh
```

`6d-fernsteuerung` und VS Code nehmen automatisch `.venv/bin/python`; ohne venv das System-Python (dann ohne Live-Stack). ruff
prüft auf Python 3.9 (`pyproject.toml`), damit der Code mit beiden läuft. `install.sh` legt Symlinks in `~/.local/bin` auf
dieses Projekt an – Änderungen wirken sofort:

- **Oberfläche** (`6d-studio.html`): Browser neu laden (Cmd+R).
- **Server und Module** (`*.py`): `6d-fernsteuerung stop` und `6d-fernsteuerung studio`. Über WLAN muss danach an der Kamera
  die Fernsteuerung neu gestartet werden (die 6D beendet sie beim Trennen). Ein laufender Live-Stack geht dabei verloren –
  die Lights liegen aber auf dem Mac: „Nachstacken“.

In VS Code (Cmd+Shift+P → „Tasks: Run Task“): Studio starten/stoppen, Log verfolgen, Tests, Installieren. Debuggen:
Startkonfiguration „6D Studio (Debug)“ – stoppt vorher das Hintergrund-Studio.

Läuft mit Python 3.9+. Fernsteuerung, Livebild, Bulb und Serien brauchen nur die Standardbibliothek (auch das System-Python
`/usr/bin/python3`); Live-Stack, Bildanalyse, Bibliothek und Auslese brauchen zusätzlich numpy und rawpy
(`requirements.txt`); die Bildverwaltung läuft ohne, nur Vorschaubilder von FITS brauchen numpy.

### Linux

Geprüft am 27.12.2026 mit Ubuntu 26.04 (GNOME, Python 3.14): alle Tests, Simulator und Studio über die
Web-Schnittstelle (Livebild, Bulb, Download, Vorschau); die echte 6D am Kabel nur bis zur Anmeldung. Offen: WLAN mit der
echten 6D, gphoto2-Befehle, PixInsight und Siril.

```bash
sudo apt install python3-venv gphoto2 avahi-utils ffmpeg
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
./install.sh
```

- **Programme:** Das Studio im Browser braucht davon nur Python. gphoto2 ist für `check`, `shoot`, `tether`, `settings` und
  ähnliche Befehle, ffmpeg für `liveview`; avahi-utils findet die Kamera im WLAN schneller (sonst Ping und ARP).
- **JPEGs und Vorschaubilder** rechnet Pillow statt sips (steht in `requirements.txt`).
- **Kabel:** GNOME hängt eine angesteckte Kamera als Laufwerk ein und hält sie fest. Das Studio und `6d-fernsteuerung` hängen
  sie aus (`gio mount -s gphoto2`); in der Dateiverwaltung ist sie danach erst nach einem Klick wieder da.
- **Programme zur Nachbearbeitung** (PixInsight, Siril, GraXpert, darktable) findet das Studio im PATH, PixInsight auch in
  `/opt/PixInsight/bin`. Als Flatpak oder AppImage installierte findet es nicht.
- **Fotos** liegen auch hier in `~/Pictures/6D-Tethering`, selbst wenn der Bilderordner `~/Bilder` heißt – änderbar mit `OUT`.
- Die Beschriftungen der Oberfläche sprechen weiter vom „Mac“ und vom „Finder“; gemeint sind Rechner und Dateiverwaltung.

### Tests

Ohne Kamera, auch Studio ↔ Simulator:

```bash
.venv/bin/python -m unittest discover -s tests                                             # alle nacheinander, ~4,5 min
for f in tests/test_*.py; do .venv/bin/python -m unittest tests.$(basename $f .py) & done; wait   # gleichzeitig, ~2,5 min
.venv/bin/ruff check studio sim tests rechner
```

`tests/test_livestack.py` und `tests/test_simulator.py` prüfen u. a.:
- k = 0,5 bei 6 °C kälteren Lights, Drehung 3,76° nach 15 min, Master mit kosmischem Treffer.
- Geführte Darks → Master → automatische Auswahl im Live-Stack.
- Lights ohne passende Darks → Darks nach Bedarf (erst zu kalt, dann passend) → von selbst gewählt.
- Flats anbieten und annehmen, während des Stapelns und danach; Darks, die erst später entstehen; Wechsel der ISO.
- Master-Flat mit Dark-Flat: Normierung je Farbkanal, Staubring sichtbar, kein passender Flat bei anderer Blende.
- Geführte Flats in Av → Rückmeldung 40 % → Dark-Flats mit von selbst gestellter ISO und Zeit → Master-Flat neu mit Dark-Flat
  → Live-Stack bietet ihn an, die Analyse meldet „Flat gleicht die Vignettierung aus“.
- Angebote vom Rechner: nur, was hier fehlt oder dort deutlich besser passt.

Die Regeln der Zuordnung stehen einzeln in `tests/test_saetze.py`: nur nach Daten und über Sitzungen hinweg, Notlösungen,
Optik am Lichtabfall, gleiche Dateinamen aus zwei Sitzungen, überholte Masters. `tests/test_studio.py` prüft auch, ob
Oberfläche und Server zusammenpassen, und spielt die gemeinsame Bibliothek durch: anbieten, holen, ablegen, ersetzen,
abbrechende Verbindung. Der Dienst läuft dabei im Test selbst – den echten Rechner erreicht kein Test.

Dazu `tests/test_auslese.py` (Wolken, Tau, Dach, Mond und Dämmerung an künstlichen Messwerten; Übernehmen und Zurücklegen),
`tests/test_himmel.py`, `tests/test_gallery.py`, `tests/test_rechner.py` (Dienst und Übertragung) und
`tests/test_usb.py`.

### Dateien des Projekts

| Pfad | Inhalt |
|---|---|
| `studio/6d-studio.py` | Server: PTP/IP zur Kamera, Vermittler für gphoto2, Web-API |
| `studio/6d-studio.html` | Bedienoberfläche (HTML/CSS/JS, keine Abhängigkeiten) |
| `studio/astro.py` | Serien für Stacking: Bildtypen, Namenskonvention, `serie.csv` |
| `studio/livestack.py` | Live-Stack: Kalibrierung mit Dark-Optimierung, Sterne finden, Ausrichten (Dreiecke + Homographie), Mitteln, Anzeige |
| `studio/analysis.py` | Bildanalyse des Stapels: Kalibrierung, Rauschgewinn, Hintergrund, Sterne – mit Empfehlungen |
| `studio/gallery.py` | Bildverwaltung: Übersicht, Vorschaubilder, Aussortieren, Übernehmen, Ordner und Aufträge für PixInsight (WBPP) und Siril, Programme finden und öffnen |
| `studio/auslese.py` | Lights auslesen: Wolken, Sternlicht, Verdeckung, Schärfe und Form der Sterne messen und vergleichen |
| `studio/himmel.py` | Bänder und Gradient entfernen: Himmel modellieren und abziehen, Nebel vorschlagen und schützen |
| `studio/pixinsight/` | Skripte für PixInsight ohne Oberfläche: Ereignisskript für WBPP (Fortschritt), Fertig entwickeln |
| `studio/rechner.py` | Anbindung an 6D Rechner: Einstellungen, Dateien abgleichen, Aufträge, Vorab-Hochladen, gemeinsame Masters |
| `studio/ptpusb.py` | USB-Kabel: libusb über ctypes, PTP-Container auf den Bulk-Endpunkten, Brücke zu PTP/IP |
| `rechner/6d-rechner.py`, `rechner/6d-rechner.service` | 6D Rechner: Dienst für PixInsight und die gemeinsamen Masters auf einem zweiten Rechner, systemd-Datei |
| `studio/saetze.py` | Kalibriersätze: aus Rohbildern und Masters bilden, Bedarf der Lights, Auswahl allein nach den Daten – für Stapeln, Verwaltung und Live-Stack |
| `studio/lichtabfall.py` | Gehört ein Flat zur Optik der Lights? Lichtabfall am Himmel und im Flat messen und vergleichen |
| `studio/calib.py` | Masters: Bias, Darks, Flats, Dark-Flats aus RAWs mitteln (κσ-Clipping), als FITS ablegen und lesen |
| `studio/imaging.py` | RAW (rawpy), JPEG, FITS, XISF (lesen), PNG; EXIF inkl. Sensortemperatur der 6D |
| `bin/6d-fernsteuerung` | Kommandozeilen-Werkzeug (bash, macOS und Linux) – startet/stoppt das Studio, gphoto2-Befehle |
| `sim/sim6d.py` | **Simulierte 6D** – PTP/IP wie die echte Kamera, Sternenhimmel-Livebild, Bulb, Download, RAWs |
| `tools/ptpip-handshake.py` | Anmeldung/Kopplung direkt an der Kamera testen (90 s Wartezeit) |
| `tools/ptp-caps.py` | Unterstützte Befehle und Eigenschaften auslesen (über das laufende Studio) |
| `tools/ptp-probe.py` | Einzelne PTP-Befehle über das Studio schicken |
| `tools/legacy/` | Erster Vermittler, ersetzt durch `6d-studio` |
| `tests/` | Tests ohne Kamera, auch Studio ↔ Simulator ([Tests](#tests)) |
| `docs/handbuch.md` | dieses Handbuch |

## 16. Protokoll der EOS 6D

PTP/IP über WLAN und PTP über USB – alles, was wir herausgefunden haben. Beobachtet am 17.11.2026 an einer echten EOS 6D
(Firmware 1.1.9) oder durch Versuche bestätigt. Ungeprüftes ist als **offen** markiert.

### Netzwerk

- Die 6D funkt nur im **2,4-GHz-Band**. Öffentliche bzw. offene WLANs trennen Geräte meist voneinander → unbrauchbar.
- Bewährt: **iPhone-Hotspot** mit „Maximale Kompatibilität“ (2,4 GHz). Mac und Kamera sind beide drin, der Mac behält Internet.
  Typische Adressen: iPhone `172.20.10.1`, Mac `172.20.10.2`, Kamera `172.20.10.3`.
- Kamera-Menü: Wi-Fi-Funktion → **Fernsteuerung (EOS Utility)** → „Netzwerk wählen“ (nicht „Einfache Verbindung“,
  sonst wäre der Mac im Kamera-WLAN ohne Internet).
- MAC-Präfix der Kamera: `2c:9e:fc` (Canon).

### Erkennung (Bonjour/mDNS)

- Dienst `_ptp._tcp`, Name `ICPO-WFTEOSSystemService<mac>`, Host `CWC<mac>.local`, Port **15740**.
- TXT-Einträge u. a.: `mn.canon.com=Canon EOS 6D`, `sid.canon.com=…`, `usbid.canon.com=3250`,
  `tid.canon.com=00000000-0000-0000-0001-FFFFFFFFFFFF` (= Kamera wartet auf Kopplung / kein Rechner eingetragen).
- Der Dienst taucht nur kurz auf und verschwindet wieder (Add/Rmv) – Erkennung muss schnell reagieren.

### Anmeldung und Kopplung

- PTP/IP-Standard: `InitCommandRequest` (GUID 16 Byte + Rechnername UTF-16 + Version 1.0) → `InitCommandAck`.
- **Die 6D antwortet erst nach ~4 s.** libgphoto2 wartet nur 2,5 s (`PTPIP_DEFAULT_TIMEOUT_S 2` + 500 ms, nicht
  einstellbar) → deshalb der Vermittler in `6d-studio`.
- `InitFail` mit Grund `0x1` = Rechner (GUID) abgelehnt.
- **Niemals Port 15740 mit einer leeren TCP-Verbindung testen** (z. B. `nc -z`): Die Kamera wertet das als
  gescheiterte Kopplung und beendet den Fernsteuermodus.
- Unsere Kennung steht in `~/.gphoto/settings` als `ptp2_ip=guid=xx:xx:…` (Rohbytes in Sendereihenfolge).
  Diese GUID ist an der Kamera gekoppelt (Rechnername „Proteus“).
- EOS Utility hat eine eigene GUID (`com.canon.EOS-Utility`, Schlüssel `EOS-initiatorGUID`); damit lehnte die 6D
  die Anmeldung in beiden Byte-Reihenfolgen ab.
- Der EOS-Utility-Helfer in der Menüleiste startet beim Anmelden automatisch und kann sich die Kamera schnappen → beenden.

### Session und Wachhalten

- Es gibt genau **eine** PTP-Session. Nach `CloseSession` lehnt die 6D alle Befehle ab („Operation Not Supported“);
  wird die TCP-Verbindung geschlossen, beendet sie den Fernsteuermodus.
  → `6d-studio` hält die Session offen, beantwortet OpenSession/CloseSession von gphoto2 selbst und rechnet
  Transaktionsnummern um.
- Ohne regelmäßige Abfragen trennt die 6D nach **~30 s**. `GetDeviceInfo` reicht nicht – nötig ist Canons
  `GetEvent` (0x9116) im Fernsteuer- (0x9114) und Ereignismodus (0x9115). Studio: alle 0,5 s.
- Abschaltautomatik: Ereignis `0xC18D` (WillSoonShutdown) → mit `KeepDeviceOn` (0x911D) antworten.
  Studio schickt `KeepDeviceOn` zusätzlich jede Minute.

### Unterstützte Canon-Befehle

Laut `GetDeviceInfo`:

| Code | Befehl | Nutzung |
|---|---|---|
| 0x910F | RemoteRelease | normales Auslösen |
| 0x9128 / 0x9129 | RemoteReleaseOn / Off | **Bulb**: On(3, 0) = Auslöser voll drücken, Off(3) = loslassen ✔︎ getestet |
| 0x9153 | GetViewFinderData(0x00100000) | Livebild, 960×640 JPEG, ~4,4 B/s über den Hotspot ✔︎ |
| 0x9158 | Zoom(1/5/10) | Lupe ✔︎ getestet (5× und zurück) |
| 0x9159 | ZoomPosition(x, y) | **offen** – Koordinatensystem angenommen 5472×3648 |
| 0x9155 | DriveLens | Fokus: 1–3 nah, 0x8001–0x8003 fern – **offen** |
| 0x911D | KeepDeviceOn | Wachhalten ✔︎ |
| – | BulbStart/BulbEnd (0x9125/0x9126) | **nicht** vorhanden |

### Eigenschaften

`SetDevicePropValueEx` 0x9110, Daten `[12][prop][wert]`:

| Code | Bedeutung | Werte |
|---|---|---|
| 0xD101 | Blende | f = 2^((v−8)/16), z. B. 0x38 = f/8 |
| 0xD102 | Zeit | 0x0C = Bulb, t = 2^(−(v−0x38)/8), z. B. 0x6D = 1/100 |
| 0xD103 | ISO | 0 = Auto, ISO = 100·2^((v−0x48)/8), z. B. 0x70 = 3200 |
| 0xD105 | Moduswahlrad | 3 = M, 4 = B |
| 0xD11C | Speicherort | 4 = nur Computer (Studio stellt dann auf Karte um) |
| 0xD1B0 | Livebild-Ausgabe | 2 = Computer, 0 = aus |
| 0xD1B1 | EVF-Modus | 1 = an |

Im Modus B behält 0xD102 den letzten M-Wert (z. B. 1/100) – Bulb erkennt man an 0xD105 = 4.

### Ereignisse

`GetEvent`-Daten: Folge von `[länge][typ][…]`, Ende = Typ 0:

| Typ | Bedeutung |
|---|---|
| 0xC189 | Eigenschaftswert: `[prop][wert]` |
| 0xC18A | erlaubte Werte: `[prop][typ][anzahl][werte…]`, je 4 Byte |
| 0xC181 | **neues Bild auf der Karte (6D)**: Handle bei Offset 8 |
| 0xC1A7 | dasselbe bei neueren Modellen (Ex64) |
| 0xC186 | Bild zum Abholen (nur bei Speicherort „Computer“) |
| 0xC18D | Kamera schaltet sich gleich ab |
| 0xC194 | Bulb-Belichtungszeit (beobachtet, nicht ausgewertet) |
| 0xC185 | Speicher-Info geändert (beobachtet) |

### Download

- `GetObjectInfo` (0x1008) → Dateiname ab Offset 52, Größe bei Offset 8; dann `GetObject` (0x1009).
  Nach dem Namen folgt die Aufnahmezeit nach der Kamera-Uhr (`20261216T223100.0`, Ende der Aufnahme).
- **Karte auflisten** (geprüft am 17.12.2026 am Kabel): `GetObjectHandles` (0x1007) mit `(0xFFFFFFFF, 0, 0)` liefert
  sofort alle Handles samt Ordnern, aufsteigend nach Ordner und Nummer (464 Stück); dritter Parameter `0xFFFFFFFF`:
  nur die oberste Ebene (`DCIM`, `MISC`), sonst der Inhalt des Ordners. Ordner haben das Format 0x3001, CR2 0xB103,
  JPEG 0x3801. `GetObjectInfo` dauert ~15 ms je Datei.
- Nach `IMG_9999` kommt `IMG_0001` in einem neuen Ordner (`101CANON`) – Namen sind also nicht eindeutig.
- Über den iPhone-Hotspot ~**1 MB/s** → RAW (21 MB) ≈ 20 s. Am Stück geladen (`GetObject`) warten so lange alle anderen Befehle.
  Deshalb lädt das Studio in Stücken (`GetPartialObject`, 0x101B, 256 KB), damit Bedienung und Bulb-Stopp nicht warten.

### PTP über USB

Geprüft am 22.11.2026 an der echten 6D (Firmware 1.1.9) mit `studio/ptpusb.py`:

- **Wi-Fi muss aus sein** – solange die Wi-Fi-Funktion an ist, meldet sich die 6D nicht am USB.
- macOS sieht sie als „Canon Digital Camera“, Hersteller 0x04A9. Interface 0 der Klasse 6 (Still Image),
  Bulk-Endpunkte **0x81** (in) und **0x02** (out), Paketgröße 512 (USB 2.0).
- Auf dem Mac öffnet der Systemdienst `ptpcamerad` jede angesteckte Kamera; libusb kann das Interface dann nicht
  belegen. Das Studio (wie `6d-fernsteuerung` für gphoto2) beendet den Dienst und belegt dann. Unter macOS 27.2.1
  übergeht er das normale Beenden (SIGTERM; geprüft am 16.12.2026) – dann hilft nur SIGKILL (`killall -9 ptpcamerad`), das macht
  das Studio nach 1 s selbst. macOS startet ihn gleich neu; er stört nicht, solange das Studio die Kamera hält.
- Dieselben Befehle wie über WLAN, dieselbe Session: OpenSession (Transaktion 0), GetDeviceInfo (503 Bytes),
  GetEvent, SetProp, RemoteRelease/Bulb, Livebild, Lupe, GetPartialObject – nur ohne die PTP/IP-Anmeldung
  (keine GUID, keine Kopplung, sofort bereit).
- **Livebild 15 Bilder/s** (Lupe 5×: 13), **Download ~10 MB/s** (RAW 19,4 MB in 2 s). Mit 2-MB-Stücken statt
  256 KB nicht schneller – das Tempo bestimmt die Kamera.
- Ein Ende der Verbindung ohne CloseSession stört nicht: Das nächste OpenSession klappt sofort.
- Schaltet die 6D ab (Abschaltautomatik), verschwindet sie vom USB-Bus; das Studio hält sie mit „Wachhalten“
  (0x911D) wach, solange es verbunden ist.
- gphoto2 durch das Studio (ptpip:127.0.0.1) geht am Kabel wie über WLAN – aber nur auf dem Standardport 15740.
  Mit `ptpip:127.0.0.1:<anderer Port>` brach gphoto2 2.5.32 direkt nach der Anmeldung ab (eigener Testclient auf
  demselben Port: alles in Ordnung).

## 17. Geprüft, Grenzen und offene Punkte

### Aufnahme und Live-Stack

- **Fokusantrieb:** an der echten 6D noch nicht ausprobiert – Richtung und Schrittgrößen sind angenommen.
- **Flats an der echten 6D:** Auswahl am Lichtabfall und Korrektur geprüft an drei Sätzen, zwei Optiken und allen Sitzungen
  bis zum 26.12.2026. Alle drei Sätze sind zu dunkel (8–14 % statt 30–60 %) und rauschen deshalb mehr als nötig. Ob die 6D im
  Modus Av bei Fernauslösung die Belichtungskorrektur übernimmt, ist offen.
- **Live-Stack:** mittelt nur (außer „Satelliten entfernen“) – für das Endbild die RAWs stapeln. Der Vordergrund verschmiert,
  weil auf die Sterne ausgerichtet wird.
- **Uhrzeit:** Datum und Uhrzeit der Masters kommen aus der Kamera – ihre Uhr sollte stimmen.
- **Noch offen:** Abgleich der Anzeige zwischen RAW und JPEG; an der echten 6D: Download-Zeit der RAWs im Live-Betrieb und die
  Temperaturwerte über eine Nacht.

### Bildverwaltung und Nachbearbeitung

- **Bildverwaltung:** MLDenoise entrauscht nur, wenn die Modelldatei bereitliegt. GraXpert ist nur über „Öffnen mit“
  angebunden.
- **Auslese:** erkennt keine gleichmäßige Bewölkung über die ganze Serie und keine einzelnen Satellitenspuren.
- **Bänder und Gradient:** kann schwache, großflächige Nebel nicht von Dunst unterscheiden – sie müssen eingekreist sein.
- **Geprüft mit Siril 1.4.5:**
  - Simulierte Lights, gestapelt mit Darks aus einer anderen Sitzung (von selbst gewählt).
  - Stapeln von 8 echten Lights mit Darks und Bias über das Studio: 21 s; alle 9 Schritte erkannt (Siril meldet
    auf Deutsch, die Schrittmarken im Skript sind sprachunabhängig); 5,1 GB Zwischenbilder gelöscht.
  - Fertig entwickeln eines Siril-Ergebnisses und eines älteren Live-Stacks (dieser wird dabei gedreht), je
    unter 2 s.
  - Die Meldung „error: no suitable data in src fits“ nach `subsky` ist harmlos (interne Kopie in Siril); das
    Ergebnis ist richtig.
- **Geprüft mit PixInsight 1.9.6 (WBPP 3.1.2) auf einem M1:**
  - WBPP über das Studio mit 12 echten Lights, 20 Darks und 30 Bias (10 Bias mit ISO 3200 blieben draußen):
    2 min 30 s, alle Schritte erkannt, Master-Light als `wbpp_12x3.2s.xisf`, 7,8 GB Zwischenbilder gelöscht.
    Typ-Erkennung (Light/Dark/Bias am Dateinamen) und Debayer-Muster (RGGB aus der CR2) stimmen.
  - Fertig entwickeln mit PixInsight: WBPP-Master 20 s, älterer Live-Stack (FITS, `TOP-DOWN`) 9 s, beide richtig
    herum. Mit Siril: dasselbe XISF in 4 s.
  - In der Oberfläche (Chrome ohne Fenster, über das DevTools-Protokoll geklickt): Programmwahl, Fortschritt,
    Ergebnis mit „Mit PixInsight entwickeln“, XISF-Vorschau, keine Fehler in der Konsole.
- **Geprüft für die Kalibrier-Bibliothek:** alle echten Sitzungen (sieben mit Lights, 11 Sätze) an einer Kopie, in Chrome
  ohne Fenster: Verwaltung, Schritt 1 jeder Sitzung, Assistent, Live-Stack mit Angebot, Wechsel und Annehmen nach dem Ende.
- **Geprüft für „Lights auslesen“:** drei echte Sitzungen (50, 24 und 69 Lights); Ansicht, Tasten, Umschalt-Klick,
  Übernehmen und Zurücklegen in Chrome ohne Fenster an einer Kopie der Sitzung.
- **Geprüft für „Bänder und Gradient entfernen“:** WBPP-Stapel (M42, Milchstraße bei 24 mm) und Live-Stacks;
  Ansicht und Ablauf bis zum fertigen Bild in Chrome ohne Fenster, danach mit Siril entwickelt. PixInsight auf talos
  hat den von Hand ebenso bearbeiteten M42-Stapel fertig entwickelt.
- **Offen:**
  - **SPCC** (Farbkalibrierung über Spektren der Gaia-Sterne) und **Astrometrie** brauchen die Gaia-Datenbank
    von PixInsight (Download über das PixInsight-Konto). Ist sie installiert, kann `6d-fertig.js` ImageSolver und
    SPCC statt ColorCalibration nehmen – noch nicht eingebaut, weil hier nicht prüfbar.
  - **RC-Astro** (BlurXTerminator, NoiseXTerminator) bräuchte eine Lizenz – nicht eingebaut; entrauscht wird mit
    MLDenoise.
  - Ein laufender Auftrag lässt sich nicht abbrechen; hängt PixInsight (z. B. an einer Lizenzmeldung – die zeigt
    es auch im Automatikbetrieb), hilft nur, PixInsight zu beenden.
  - Mehrere Light-Gruppen (z. B. zwei Belichtungszeiten) ergeben mehrere Master-Lights; das Studio nimmt das
    neueste beschnittene, die anderen bleiben in `wbpp/master/`.
  - „Öffnen mit“ startet die Programme mit `open -a`; ausprobiert in den Tests nur mit einem Ersatz.

### Rechner talos

- Auf talos (Ubuntu 24.04, RTX 4090) im Heimnetz eingerichtet und gemessen. Siril läuft nur auf dem Mac. RC-Astro
  (BlurXTerminator, NoiseXTerminator) ist nicht eingerichtet (keine Lizenz).
- **Geprüft auf talos (Ubuntu 24.04, Ryzen 5 5600X, RTX 4090) vom Mac aus:**
  - WBPP über das Studio mit 12 Lights, 20 Darks, 30 Bias: 62 Rohbilder (1,2 GB) in 11–12 s hoch, Ergebnis
    (260 MB) in 2 s zurück.
    | Daten von WBPP | Zeit |
    |---|---|
    | M1 MacBook (SSD) | 146 s |
    | talos, Festplatte | 172 s – Debayern 45 s, Ausrichten 40 s |
    | **talos, NVMe-SSD** (`/boot/6d-rechner`) | **106 s** – Debayern 14 s, Ausrichten 13 s; vom Mac aus mit Hochladen 149 s, ohne (Rohbilder schon dort) 108 s |
    | talos, im RAM (Obergrenze für die SSD) | 89 s – Debayern 7 s, Ausrichten 6 s |
  - Der erste Start von PixInsight nach längerer Pause dauert auf talos 35 s statt 2 s: `/opt/PixInsight` liegt auf
    der Festplatte und kommt erst dann in den Zwischenspeicher (gemessen 25.11.2026: WBPP 136 s statt 106 s).
  - Fertig entwickeln mit MLDenoise auf der RTX 4090: [Die Grafikkarte](#die-grafikkarte).
  - Dienst als systemd-Dienst des Benutzers mit `xvfb-run`, Firewall, Neustart.
- **Geprüft auf dem Mac (M1):** Dienst lokal mit dem echten PixInsight 1.9.6, Studio über die Oberfläche (Chrome ohne
  Fenster): einrichten, hochladen, WBPP, Ergebnis zurück; zweiter Lauf ohne neues Hochladen, nicht passende Bias auf
  dem Rechner gelöscht. Tests: `tests/test_rechner.py`, `tests/test_simulator.py` 9f.
- **Gemeinsame Bibliothek:** geprüft am 28.12.2026 unter Linux mit dem Dienst und zwei Studios als eigenen Prozessen auf einem
  Rechner, Masters vom Sensor-Simulator (5 MB), Oberfläche in Firefox ohne Fenster; dazu ausgeschalteter Rechner und
  abbrechende Verbindung. Noch nicht geprüft: auf talos selbst, über das Heimnetz und mit Masters der echten 6D.
- **Absturz von PixInsight:** Ein Lauf von WBPP stürzte auf dem Mac mitten in der lokalen Normalisierung ab
  (SIGABRT in `LocalNormalizationThread`, Modul ImageCalibration – ein Fehler in PixInsight); in `wbpp/master/`
  lagen da noch die Masters des Laufs davor. Derselbe Lauf mit geleertem `wbpp/` ging durch. Das Studio und der
  Dienst melden das jetzt mit dem Schritt, löschen die Zwischenbilder und versuchen es bei der lokalen
  Normalisierung einmal ohne sie – mit Warnung im Auftrag.
- **Hinweis:** PixInsight setzt `LC_ALL=en_US.utf8`; fehlt die Sprachumgebung, warnt es bei jedem Start (läuft
  trotzdem) – `sudo locale-gen en_US.UTF-8` beseitigt die Warnung.
- **Offen:**
  - Tailscale für unterwegs (Schritt 10 der [Einrichtung](#rechner-einrichten--linux-pc)) – noch nicht eingerichtet; bisher nur im Heimnetz.
  - Grafikspeicher: Läuft auf talos der Sprachmodell-Server (`ninfer-serve`, als root), entrauscht MLDenoise auf
    dem Prozessor (370 s statt 19 s) – ohne Hinweis im Studio. Ideen: der Dienst prüft vor dem Entrauschen den
    freien Grafikspeicher und warnt; oder er darf den Server dafür anhalten (bräuchte eine sudo-Regel).
  - Kein Abbrechen eines laufenden Auftrags (weder im Studio noch auf dem Rechner).
  - Laufende Vorschauen (alle N Bilder ein schnelles Ergebnis vom Rechner neben dem Live-Stack) – geplant.

## 18. Änderungen

**28.12.2026**
- **Gemeinsame Bibliothek:** Master-Bias und -Darks liegen auf dem Rechner, jeder Computer mit dem Studio kann sie nutzen. Neue
  legt das Studio dort ab; passen sie zu den Lights besser als die eigenen, fragt der Live-Stack, ob er sie holen soll
  ([Gemeinsame Bibliothek](#gemeinsame-bibliothek-auf-dem-rechner)). Der Dienst auf dem Rechner braucht dafür die neue Fassung
  ([Rechner aktualisieren](#rechner-aktualisieren)).
- **Behoben:** Brach das Herunterladen vom Rechner ab, blieb die halbe Datei unter dem richtigen Namen liegen und galt als
  Ergebnis. Riss die Verbindung mitten in einer Antwort ab, galt ein Auftrag als gescheitert, obwohl er auf dem Rechner
  weiterlief, und das Vorab-Hochladen blieb bis zum nächsten Start des Studios stehen.

**27.12.2026**
- **Linux:** Studio, Simulator, `6d-fernsteuerung` und `install.sh` laufen jetzt auch dort ([Linux](#linux)). Die beiden Skripte
  sind bash statt zsh, Vorschaubilder rechnet Pillow statt sips, und die Kamera am Kabel wird aus der Dateiverwaltung gelöst.
- **Behoben:** Wer während der Anmeldung am Kabel auf WLAN umschaltete, bekam trotzdem die Verbindung am Kabel. Und der
  Simulator verlangte auf einem neuen Rechner erst eine Kopplung mit einer echten Kamera.
- **Kalibrier-Bibliothek nur nach Daten:** Darks, Flats, Bias und Dark-Flats aller Sitzungen bilden eine Bibliothek. Was zu
  welchen Lights passt, entscheiden allein die Daten der Bilder; die eigene Sitzung hat keinen Vorrang mehr. Vorher galt das
  nur für Darks: Flats kamen aus der eigenen Sitzung, ohne Prüfung der Optik, und Sätze anderer Nächte zählten nur, wenn es
  einen Master gab. Die „Darkverwaltung“ geht darin auf.
- **Optik am Lichtabfall:** Teleskope melden der Kamera keine Blende und Brennweite. Das Studio vergleicht jetzt den Randabfall
  am Himmel der Lights mit dem der Flats und erkennt so, was zusammengehört.
- **Live-Stack:** bindet passende Darks und Bias aus allen Nächten von selbst ein und baut fehlende Masters vorher. Passende
  Flats bietet er an; nimmt man sie, stapelt er alle Lights damit neu – auch nach dem Ende. Kalibrierung im laufenden Stapel
  wechselbar, bei anderer ISO oder Zeit wählt er neu.
- **Nachstacken** fragt nach, wenn noch der Stapel einer anderen Sitzung läuft, und nimmt kein Light doppelt.
- **Serien** laden die RAWs von Darks, Bias und Flats in der Vorgabe auf den Mac. Vorher blieben sie auf der Karte und fehlten
  der Bibliothek.
- **Behoben:** Kalibrierbilder zweier Sitzungen mit gleichen Kameranamen (`IMG_0001`) hätten den Export für WBPP abgebrochen.
- **Strichspuren und starke Unschärfe** erkennt die Prüfung jetzt auch, wenn die ganze Serie betroffen ist, und das Studio
  sagt es vor dem Stapeln. Vorher verglich sie nur untereinander: Bei 50 Lights ohne Nachführung (Orion, 26.12.2026) sah
  sie die Striche deshalb nicht, und WBPP brach mit „Unable to find an initial linear transformation“ ab. Schon gespeicherte
  Prüfungen gelten nach den neuen Grenzen, auch die Meldung von WBPP ist jetzt verständlich.

**22.12.2026**
- **Lights auslesen:** Die Prüfung vergleicht jetzt Himmel, Sternlicht, Schärfe und Form der Sterne mit den anderen
  Lights der Serie und findet auch Wolkenbänder (vorher 3 von 50 Lights, jetzt 26). Neue Ansicht zum Durchblättern wie
  Blink, mit Verlauf der Messwerte, drei Stufen und Auswahl von Hand; doppelt so schnell (13 s für 50 Lights).
- **Handbuch:** `docs/handbuch.md` ersetzt die einzelnen Dateien in `docs/`; das README ist nur noch eine Kurzfassung.

**17.12.2026**
- **Bänder und Gradient entfernen:** neuer Schritt vor dem Fertig-Entwickeln, mit eingekreisten Nebeln, Vorschau und drei
  Stufen. An M42 (24 × 15 s) sank die Schwankung des Himmels von 2,4 auf 0,02 ADU, die Nebel blieben gleich hell.
- **Behoben:** Der Abgleich mit dem Rechner verglich nur die Dateigröße. Ein bearbeiteter, gleich großer Stapel ging
  deshalb nicht hoch, und der Rechner entwickelte die alte Fassung. Jetzt zählt auch die Änderungszeit; eine auf dem
  Rechner neuere Fassung überschreibt das Studio nicht, sondern meldet sie.
- **Darkverwaltung:** Darks aller Nächte als Sätze nach ISO, Zeit und Sensortemperatur. Stapeln mit PixInsight, Siril
  und Rechner sowie der Live-Stack nehmen den passenden Satz von selbst; die erlaubte Abweichung ist einstellbar. Fehlt
  einer, nimmt ihn die geführte Aufnahme mit ISO und Zeit der Lights auf und prüft die Temperatur. Vorher zählten nur
  ISO und Zeit, und Darks anderer Nächte nur, wenn es einen Master davon gab.
- Geladene Dark-Serien (ab 3 RAWs) bekommen ihren Master von selbst. Kommen Darks dazu, ist er „veraltet“ und lässt
  sich neu erstellen.
- **Kalibrierbilder von der Karte nachladen:** Darks, Bias und Flats bleiben normalerweise auf der Speicherkarte –
  beim Stapeln fehlten sie dann stillschweigend (Streifen, Staubflecken). Jetzt warnt die Bildverwaltung, fragt vor dem
  Stapeln ohne Darks oder Flats nach und holt die RAWs mit **Von der Kamera laden**. Zugeordnet wird nach Name und
  Aufnahmezeit, denn nach `IMG_9999` zählt die 6D wieder ab `IMG_0001`. An der echten Karte geprüft: 45 von 45
  Bildern in 0,9 s gefunden.

**16.12.2026**
- **USB-Kabel:** Hielt der macOS-Dienst `ptpcamerad` die Kamera fest und ließ sich nicht normal beenden, kam das
  Studio nicht an sie heran und meldete trotzdem „beendet“. Jetzt prüft es, ob der Dienst wirklich weg ist, beendet
  ihn nötigenfalls zwangsweise und belegt die Kamera sofort danach; `6d-fernsteuerung` (gphoto2 am Kabel) ebenso.

**23.11.2026**
- **Rechner talos eingerichtet** (Ubuntu 24.04, RTX 4090): PixInsight 1.9.6 (GPU-Ausgabe), Dienst als
  systemd-Dienst, Daten auf der NVMe-SSD – Schritte in [Kapitel 10](#10-rechner-talos). WBPP mit 12 Lights: 106 s auf talos
  (Festplatte 172 s, M1 146 s), vom Mac aus mit Hochladen 149 s.
- **KI-Entrauschen mit MLDenoise** beim Fertig-Entwickeln: auf dem Rechner, wenn dort ein Modell (`MLDenoise_v42.xmlm`
  von pixinsight.com/dist) in `<daten>/modelle/` liegt – 19 s auf der RTX 4090 statt 109 s auf dem M1; auf dem Mac,
  wenn eines in `~/.config/6d-studio/modelle/` liegt. Schlägt es fehl, wird ohne Entrauschen fertig entwickelt,
  mit Warnung. (Ist der Grafikspeicher belegt, rechnet MLDenoise ohne Meldung auf dem Prozessor – nachgemessen
  am 25.11.: 370 s statt 19 s.)
- Tests lesen und schreiben die echten Rechner-Einstellungen nicht mehr (der Pfad wurde beim ersten Import
  festgelegt).

**22.11.2026**
- **USB-Kabel:** Das Studio geht jetzt auch am Kabel – Livebild, Bulb, Serien, Downloads, Live-Stack und der
  gphoto2-Zugang wie über WLAN. Umschalten in der Kopfzeile (**WLAN | Kabel**) oder mit `6d-fernsteuerung usb` /
  `wlan`. Technik: `studio/ptpusb.py` – libusb über ctypes (keine Python-Pakete nötig) und eine Brücke, die für das
  Studio aussieht wie die PTP/IP-Verbindung.
- `6d-fernsteuerung usb` beendet das Studio nicht mehr und vergisst die WLAN-IP nicht; die Verbindungsart steht in
  `~/.gphoto/6d-verbindung`.
- Geprüft an der echten 6D am Kabel: Anmeldung in unter 1 s, Livebild 15 Bilder/s, ISO ändern, Lupe,
  Bulb-Testbild mit Download (RAW 19,4 MB, ~10 MB/s), gphoto2 durch das Studio, Umschalten Kabel → WLAN → Kabel.
  Einzelheiten: [PTP über USB](#ptp-über-usb).

**20.11.2026**
- **Rechner:** PixInsight auf einem zweiten Rechner (`rechner/6d-rechner.py`, Anbindung `studio/rechner.py`).
  Auf dem Rechner stapeln und entwickeln, Abgleich der Rohbilder, wahlweise Vorab-Hochladen während der Serie;
  Einrichtung in [Kapitel 10](#10-rechner-talos).
- **WBPP robuster:** `wbpp/` wird vor jedem Lauf geleert (keine `_(1)`-Kopien der Masters mehr); stürzt PixInsight
  ab, nennt der Auftrag den Schritt, die Zwischenbilder werden gelöscht, und bei der lokalen Normalisierung läuft
  WBPP einmal ohne sie (gesehen: PixInsight 1.9.6, SIGABRT in `LocalNormalizationThread`).
- **PixInsight** in der Bildverwaltung: Programmwahl „Nachbearbeiten mit PixInsight | Siril“.
  - **Mit PixInsight stapeln:** WBPP ohne Oberfläche, Fortschritt mit den Schritten von WBPP, Master-Light als
    `pixinsight/wbpp_<n>x<Zeit>s.xisf`, Zwischenbilder werden gelöscht.
  - **Fertig entwickeln mit PixInsight:** GradientCorrection, BackgroundNeutralization, ColorCalibration,
    MultiscaleAdaptiveStretch, SCNR → JPEG und 16-Bit-TIFF (`studio/pixinsight/6d-fertig.js`).
  - Siril entwickelt jetzt auch XISF fertig.
- **XISF** in der Bildverwaltung: Vorschau und Aufnahmedaten (eigener Leser, `imaging.read_xisf`).
- Der Ordner für WBPP heißt jetzt `pixinsight/Rohbilder/`; ein neuer Export lässt Ergebnisse und `wbpp/` stehen.
- „Fertig“ zählt nur, was der Lauf eben geschrieben hat – ein älteres fertiges Bild gleichen Namens täuscht keinen
  Erfolg mehr vor.

**19.11.2026**
- **Nachbearbeitung** in der Bildverwaltung als Ablauf: Prüfen (Lights mit anderem Ausschnitt, Wolken, Unschärfe
  finden und aussortieren) → mit Siril stapeln (Fortschritt, Zwischenbilder werden gelöscht) → fertig entwickeln
  (Hintergrund, Grünstich, Strecken → JPEG/TIFF). Geprüft mit Siril 1.4.5.
- Bildverwaltung zeigt immer Kamera- und Simulator-Ablage, dazu „Ergebnisse“ mit allen Live-Stacks und
  Siril-Ergebnissen.
- **FITS** jetzt von unten nach oben wie Siril – vorher standen Live-Stacks in Siril auf dem Kopf, und ein Master
  hätte gespiegelt über den Lights gelegen. Ältere Dateien werden vor der Benutzung in Siril gedreht.
- **Bildverwaltung** (Anzeige „Bilder“, `studio/gallery.py`):
  - Sitzungen, Einzelaufnahmen und Bibliothek mit Vorschaubildern und Aufnahmedaten;
  - aussortieren, Einzelaufnahmen in Sitzungen übernehmen;
  - „Öffnen mit“ installierten Programmen;
  - Ordner für PixInsight WBPP mit Listen;
  - Siril-Arbeitsordner mit Vorverarbeitungs-Skript, mit installiertem Siril direkt ausführbar.
  - Recherche dazu in [Kapitel 11](#11-pixinsight-siril-und-andere-programme).
- **Flats und Dark-Flats** in Live-Stack und Bibliothek:
  - Master-Flat mit Abzug von Dark-Flat oder Bias und Helligkeitsausgleich;
  - automatische Auswahl nach Optik (Blende, Brennweite, Objektiv aus dem EXIF);
  - Division je Farbkanal normiert;
  - geführte Aufnahme mit Rückmeldung zur Flat-Helligkeit;
  - Dark-Flats mit von selbst gestellter ISO und Zeit, danach Neubau des Master-Flats;
  - Bildanalyse prüft, ob der Flat passt.
- Gleiche Bilder noch einmal als Master gebaut ersetzen den alten Master.
- **Bildanalyse** im Live-Stack mit Empfehlungen für Darks, Bias und Flats (`studio/analysis.py`).
- Ausrichtung per **Homographie** – keine Doppelsterne mehr am Rand bei Weitwinkel.
- **Hintergrund ebnen** in der Stack-Anzeige – keine schwarz abgeschnittenen Ecken mehr.
- Dark-Optimierung rechnet ohne die Hotpixel der Hotpixel-Karte, k bis 4. Vorher trieben die Hotpixel k an den
  Anschlag 2.
- Das Studio startet immer mit dem Kamerabild; zum Live-Stack nur per Klick oder <kbd>V</kbd>.
- Das grüne Quadrat (Stern-Messung) bleibt beim angeklickten Stern statt zu springen.
- Fortlaufende Bildnummern, auch wenn eine Serie startet, während die vorige noch lädt.

**18.11.2026**
- Assistent und Master-Erstellung lehnen Darks unter 1 s ab (das wären Bias).
- **Live-Stack** mit Dark-Optimierung wie Siril; **Dark-/Bias-Bibliothek** mit geführter Aufnahme.
- **Serien für Stacking** mit Namenskonvention und `serie.csv`; Ablauf für Kalibrierbilder.
- Entwicklungsumgebung mit venv.

**17.11.2026**
- 6D Studio: WLAN-Fernsteuerung mit Livebild, Lupe, Fokus, Bulb, Download.
- Kamera-Simulator für die Entwicklung ohne Kamera.

## 19. Quellen

### PixInsight, Siril und Nachbearbeitung

- PixInsight 1.9.6, WBPP-Quelltext: `src/scripts/BatchPreprocessing/BPP-Helper.js` (`imageTypeFromKeyword`,
  `getImageTypeFromPath`, `getExposureTimeFromPath`), `BPP-StackEngine.js` (Reihenfolge Kopf → Pfad, XISF-Masters),
  `BPP-Main.js` und `BPP-Automation.js` (Automatikbetrieb), `BPP-OperationQueue.js` und
  `examples/event-script-example.js` (Ereignisskript)
- PixInsight 1.9.6, `doc/docs/CommandLineInterface` (Argumente des Programms, `-n`, `-r`, `--automation-mode`,
  `--force-exit`), `doc/tools/GradientCorrection`, `doc/tools/MultiscaleAdaptiveStretch`
- XISF 1.0: [Spezifikation](https://pixinsight.com/doc/docs/XISF-1.0-spec/XISF-1.0-spec.html) (auch in
  `doc/docs/XISF-1.0-spec`)
- PixInsight-Forum: [Frame-Typ aus dem Dateinamen](https://pixinsight.com/forum/index.php?topic=4405.0),
  [Bildtyp automatisch erkennen](https://pixinsight.com/forum/index.php?threads/batch-preprocessing-script-autodetect-image-type.11082/)
- Siril: [Skripte](https://siril.readthedocs.io/en/stable/scripts/Script-files.html),
  [Handbuchseite siril/siril-cli](https://www.mankier.com/1/siril),
  [OSC_Preprocessing.ssf](https://gitlab.com/free-astro/siril/-/raw/master/scripts/OSC_Preprocessing.ssf),
  [Bash-Skripte, Programmpfad auf dem Mac](https://siril.org/tutorials/bash-scripts/)
- GraXpert: [GitHub](https://github.com/Steffenhir/GraXpert), [PyPI (Kommandozeile)](https://pypi.org/project/graxpert/)
- Programmübersichten: [Night Sky Pix – Software](https://nightskypix.com/best-image-processing-software-for-astrophotography/),
  [AstroBackyard](https://astrobackyard.com/image-processing-software/),
  [Mac Observatory – Mac-Astro-Software](https://mac-observatory.squarespace.com/mac-astronomy-software)
- Milchstraße mit Vordergrund: [Starry Landscape Stacker (App Store)](https://apps.apple.com/gb/app/starry-landscape-stacker/id550326617?mt=12),
  [PetaPixel: Milky Way stacking](https://petapixel.com/2016/02/20/stack-photos-epic-milky-way-landscapes)

### Live-Stacking und Kalibrierung

- Siril: [Live stacking](https://siril.readthedocs.io/en/latest/Livestack.html),
  [Kalibrierung und Dark-Optimierung](https://siril.readthedocs.io/en/latest/preprocessing/calibration.html),
  [Quelltext der Dark-Optimierung](https://gitlab.com/free-astro/siril/-/blob/master/src/core/preprocess.c),
  [Skripte und Ordnerstruktur](https://siril.org/tutorials/first-steps/), [FAQ zu DSLR-Darks](https://siril.org/faq/)
- Beispiel-RAW der 6D zum Prüfen von rawpy und Temperatur: [raw.pixls.us](https://raw.pixls.us/data/Canon/EOS%206D/)
- SharpCap: [Live Stacking](https://docs.sharpcap.co.uk/2.9/13_LiveStacking.htm),
  [Forum: Kalibrierung live](https://forums.sharpcap.co.uk/viewtopic.php?p=26404)
- ASIAIR: [Review Live Stacking](https://www.zwoastro.com/2020/04/21/review-live-stacking-with-the-asiair-pro-by-david-parks/),
  [Eastwind Astro](https://eastwindastro.blogspot.com/2021/03/asiair-pro-live-stacking.html)
- OpenLiveStacker: [Handbuch](https://github.com/artyom-beilis/OpenLiveStacker/wiki/Open-Live-Stacker-Manual)
- ALS: [Projekt (Mirror)](https://github.xiaohuzi123231346.workers.dev/deufrai/als)
- N.I.N.A.: [Imaging-Optionen / Dateimuster](https://nighttime-imaging.eu/docs/master/site/tabs/options/imaging/)
- Dark-Temperatur: [Astro Pixel Processor Forum](https://www.astropixelprocessor.com/community/main-forum/exif-data-canon-sensor-temperature/),
  [Dark Master](https://sourceforge.net/p/darkmaster/wiki)
