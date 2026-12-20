"""GET /api/race?bars=4000&seed=7: sort the same random bars with both programs, now, and stream their frames.

Each line is `rattle` or `python`, the microseconds that it has spent sorting, the bars in order, and a sample of heights.
They run one after the other, so that neither takes processor time from the other.
"""

import os
import pathlib
import subprocess
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

PROGRAMS = pathlib.Path(__file__).resolve().parent.parent / "programs"
SIZES = {"1000", "4000", "8000"}
FRAMES = "60"
COMMANDS = [("rattle", [str(PROGRAMS / "race")]), ("python", [sys.executable, str(PROGRAMS / "race.py")])]


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        bars, seed = query.get("bars", [""])[0], query.get("seed", [""])[0]
        # `isascii` matters: `isdigit` alone also accepts digits that the programs can't read.
        if bars not in SIZES or not (seed.isascii() and seed.isdigit() and len(seed) <= 9):
            self.send_error(400, "bars is 1000, 4000 or 8000, and seed has up to 9 digits")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        for name, command in COMMANDS:
            self.run_one(name, [*command, bars, seed, FRAMES])

    def run_one(self, name, command):
        try:
            run = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                   env={"PATH": os.environ.get("PATH", "")})
        except OSError:
            self.line(f"{name} error")
            return
        try:
            for frame in run.stdout:
                self.line(f"{name} {frame.strip()}")
            if run.wait(timeout=5) != 0:
                self.line(f"{name} error")
        finally:
            # The visitor may have left in the middle of a race.
            if run.poll() is None:
                run.kill()
                run.wait()
            run.stdout.close()

    def line(self, text):
        self.wfile.write(text.encode() + b"\n")
        self.wfile.flush()
