"""Serve the page and the race on http://127.0.0.1:8123, for development. `NO_RACES=1` shows the recorded ones."""

import os
import pathlib
import sys
from http.server import ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).parent / "api"))
from race import KINDS, handler


class Local(handler):
    def do_GET(self):
        if self.path.startswith("/api/race"):
            return self.send_error(429) if os.environ.get("NO_RACES") else super().do_GET()
        recorded = {f"/recorded/{kind}.txt" for kind in KINDS}
        name = self.path.lstrip("/") if self.path in recorded else "index.html"
        page = (pathlib.Path(__file__).parent / "public" / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"text/{'plain' if name.endswith('.txt') else 'html'}; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)


ThreadingHTTPServer(("127.0.0.1", 8123), Local).serve_forever()
