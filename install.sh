#!/bin/sh
# Local installation for macOS and Linux. No register or model requests.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src"
if ! command -v python3 >/dev/null 2>&1; then
    echo 'Bitte zuerst Python 3.12 installieren.' >&2
    exit 1
fi
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if ! .venv/bin/python -m fundspace.design.font_setup; then
    echo 'Schriftbezug nicht vollstaendig. Fundspace verwendet Ersatzschriften.'
fi
echo 'Installation abgeschlossen.'
