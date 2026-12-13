"""Start the local Fundspace web app after verified SQLite activation."""
from __future__ import annotations

import sys


def main() -> int:
    from fundspace.platform_support import require_windows
    from fundspace.storage.migration import main as prepare_storage

    try:
        require_windows()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if prepare_storage() != 0:
        return 1

    import uvicorn

    print("Fundspace-Web wird lokal unter http://127.0.0.1:8501 bereitgestellt.")
    print("Beende den Server mit Ctrl+C. Beim Neustart wird keine Recherche automatisch fortgesetzt.")
    uvicorn.run(
        "fundspace.api_server:app",
        host="127.0.0.1",
        port=8501,
        proxy_headers=False,
        server_header=False,
        access_log=False,
        log_level="info",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
