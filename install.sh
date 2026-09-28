#!/usr/bin/env bash
# Build and install the current version. Works from any directory:
#   ~/Desktop/My\ Projects/recorder/install.sh
set -euo pipefail
if [ "$EUID" -eq 0 ]; then
  echo "Run without sudo; the script asks for it when installing the .deb." >&2
  exit 1
fi
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
deb="$("$HERE/build.sh")"
echo "== installing $deb"
sudo apt install -y "$deb"
if ! command -v whisper-ctranslate2 >/dev/null && [ ! -x "$HOME/.local/bin/whisper-ctranslate2" ]; then
  echo "== installing whisper-ctranslate2 (pipx, user level)"
  pipx install whisper-ctranslate2
fi
echo "== done: open Recorder from the app menu, or run: recorder"
