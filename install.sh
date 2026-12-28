#!/usr/bin/env bash
# Installiert 6D Studio aus diesem Projektordner – auf macOS und Linux, ohne Administratorrechte.
#
# Statt Kopien werden Symlinks in ~/.local/bin angelegt – Änderungen im Projekt
# wirken dadurch sofort:  Oberfläche (HTML) nach Neuladen im Browser,
# Python-Code nach  „6d-fernsteuerung stop“ + „6d-fernsteuerung studio“.
#
#   ./install.sh            Symlinks anlegen, Abhängigkeiten prüfen
#   ./install.sh --cleanup  zusätzlich alte Kopien (~/.local/share/6d-studio) löschen
#
# Fehlende Programme und Python-Pakete werden nur gemeldet, nicht installiert.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd -P)"
BIN="$HOME/.local/bin"
if [[ $(uname) == Darwin ]]; then
  MACOS=1 PYTHON=/opt/homebrew/bin/python3 INSTALL="brew install" RC="~/.zshrc"
else
  MACOS="" PYTHON=python3 INSTALL="sudo apt install" RC="~/.bashrc oder ~/.profile"
fi

mkdir -p "$BIN"
chmod +x "$ROOT/studio/6d-studio.py" "$ROOT/bin/6d-fernsteuerung" "$ROOT"/tools/*.py
ln -sfn "$ROOT/studio/6d-studio.py"  "$BIN/6d-studio"
ln -sfn "$ROOT/bin/6d-fernsteuerung" "$BIN/6d-fernsteuerung"
rm -f "$BIN/6d-ptpip-proxy"                       # ersetzt durch 6d-studio
echo "✔︎ 6d-studio, 6d-fernsteuerung → $ROOT"

if [[ ${1:-} == --cleanup ]]; then
  if pgrep -f "$HOME/.local/share/6d-studio" >/dev/null; then
    echo "⚠︎ Ein altes Studio läuft noch aus ~/.local/share – erst „6d-fernsteuerung stop“."
  else
    rm -rf "$HOME/.local/share/6d-studio" && echo "✔︎ alte Kopie ~/.local/share/6d-studio entfernt"
  fi
elif [[ -d $HOME/.local/share/6d-studio ]]; then
  echo "ℹ︎ Alte Kopie ~/.local/share/6d-studio vorhanden – nach dem nächsten Studio-Neustart: ./install.sh --cleanup"
fi

# Abhängigkeiten
command -v gphoto2 >/dev/null || echo "ℹ︎ gphoto2 fehlt – nur für shoot, tether, settings … nötig: $INSTALL gphoto2"
command -v ffplay  >/dev/null || echo "ℹ︎ ffplay fehlt – nur für „6d-fernsteuerung liveview“ nötig: $INSTALL ffmpeg"
if [[ -z $MACOS ]]; then
  for t in curl lsof; do command -v $t >/dev/null || echo "✘ $t fehlt – $INSTALL $t"; done
  command -v avahi-browse >/dev/null ||
    echo "ℹ︎ avahi-browse fehlt – findet die Kamera im WLAN schneller: $INSTALL avahi-utils"
fi
[[ ":$PATH:" == *":$BIN:"* ]] || echo "✘ $BIN ist nicht im PATH (in $RC ergänzen)"
if [[ -x $ROOT/.venv/bin/python ]]; then
  echo "✔︎ venv: $("$ROOT/.venv/bin/python" --version)"
  MODULES="numpy, rawpy"; [[ -n $MACOS ]] || MODULES="$MODULES, PIL"      # ohne macOS rechnet Pillow die Vorschau
  "$ROOT/.venv/bin/python" -c "import $MODULES" 2>/dev/null \
    && echo "✔︎ $MODULES da – Live-Stack, Kalibrier-Bibliothek und Vorschaubilder verfügbar" \
    || echo "ℹ︎ Für Live-Stack, Kalibrier-Bibliothek und Vorschaubilder: .venv/bin/pip install -r requirements.txt"
else
  echo "ℹ︎ Keine venv – für Live-Stack, Vorschaubilder und zum Entwickeln:"
  echo "  $PYTHON -m venv .venv && .venv/bin/pip install -r requirements-dev.txt"
fi
grep -q '^ptp2_ip=guid=' "$HOME/.gphoto/settings" 2>/dev/null \
  && echo "✔︎ Kopplung (GUID) in ~/.gphoto/settings vorhanden" \
  || echo "ℹ︎ Noch keine Kopplung (nur für WLAN nötig) – siehe docs/handbuch.md, Abschnitt „Erstes Koppeln“"
