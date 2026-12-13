#!/bin/sh
# Same verified SQLite activation as the Windows launcher.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src"
if [ ! -x .venv/bin/python ]; then
    echo 'Bitte zuerst das Installationsskript ausfuehren.' >&2
    exit 1
fi
.venv/bin/python -m fundspace.storage.migration
exec .venv/bin/python -m streamlit run src/fundspace/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
