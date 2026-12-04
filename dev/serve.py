"""Serve the map card like Home Assistant does, for dev/preview.html.

    python dev/serve.py [port]
"""

from __future__ import annotations

import http.server
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WWW = ROOT / "custom_components" / "radiation_watch" / "www"
ROUTES = {
    "/radiation_watch/static/": WWW / "lib",
    "/radiation_watch/": WWW,
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        path = path.split("?", 1)[0]
        for prefix, folder in ROUTES.items():
            if path.startswith(prefix):
                return str(folder / path[len(prefix):])
        return str(ROOT / "dev" / (path.lstrip("/") or "preview.html"))

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8772
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
