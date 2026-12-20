"""Serve the page and the race on http://127.0.0.1:8123, for development."""

import pathlib
import sys
from http.server import ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).parent / "api"))
from race import handler


class Local(handler):
    def do_GET(self):
        if self.path.startswith("/api/race"):
            return super().do_GET()
        page = (pathlib.Path(__file__).parent / "public/index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)


ThreadingHTTPServer(("127.0.0.1", 8123), Local).serve_forever()
