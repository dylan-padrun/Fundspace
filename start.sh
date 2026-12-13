#!/bin/sh
# Same verified SQLite activation and local web server as the Windows launcher.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src"
if [ ! -x .venv/bin/python ]; then
    echo 'Bitte zuerst das Installationsskript ausfuehren.' >&2
    exit 1
fi
exec .venv/bin/python -m fundspace.web.start
