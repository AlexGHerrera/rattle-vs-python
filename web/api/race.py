"""GET /api/race?kind=same&seed=7: run a race now, and stream it.

One program sorts some bars once. After each bit of its work, the other gets as much time, and sorts new bars as many
times as it can. They take turns, so that neither takes processor time from the other.

Lines: `frame MICROS DONE HEIGHTS...` from the first, and `laps COUNT` from the second.
"""

import os
import pathlib
import subprocess
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

PROGRAMS = pathlib.Path(__file__).resolve().parent.parent / "programs"
# `RATTLE_RUNNER` is an emulator, for a computer that can't run the program itself.
RATTLE = [*os.environ.get("RATTLE_RUNNER", "").split(), str(PROGRAMS / "race")]
PYTHON = [sys.executable, str(PROGRAMS / "race.py")]
# What sorts once, what does laps, the bars and the frames.
KINDS = {
    "same": (PYTHON, RATTLE, "12000", 150),  # The same method in both.
    "builtin": (RATTLE, PYTHON, "60000", 60),  # Python's own sort, which is written in C.
    "slow": (RATTLE, None, "12000", 150),  # Just the frames of one sort, to play them slowly.
}


def start(command):
    return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                            env={"PATH": os.environ.get("PATH", "")})


def ask(program, line):
    program.stdin.write(f"{line}\n")
    program.stdin.flush()
    answer = program.stdout.readline().strip()
    if not answer:
        raise RuntimeError("a program stopped in the middle of a race")
    return answer


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        kind, seed = query.get("kind", [""])[0], query.get("seed", [""])[0]
        # `isascii` matters: `isdigit` alone also accepts digits that the programs can't read.
        if kind not in KINDS or not (seed.isascii() and seed.isdigit() and len(seed) <= 9):
            self.send_error(400, "kind is same, builtin or slow, and seed has up to 9 digits")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        once, again, bars, frames = KINDS[kind]
        programs = []
        try:
            programs.append(start([*once, "step", bars, seed, str(frames)]))
            if again:
                programs.append(start([*again, "laps", bars, seed]))
            self.line("frame " + programs[0].stdout.readline().strip())
            for _ in range(frames):
                frame = ask(programs[0], "go")
                laps = ask(programs[1], frame.split(" ", 1)[0]) if again else None
                self.line(f"frame {frame}" + (f"\nlaps {laps}" if again else ""))
            self.line("end")
        except (OSError, RuntimeError) as error:
            # The visitor may have left, or a program can't run here. Without `end`, the page knows that it's no race.
            print("race failed:", repr(error), file=sys.stderr)
        finally:
            for program in programs:
                program.kill()
                program.wait()

    def line(self, text):
        self.wfile.write(text.encode() + b"\n")
        self.wfile.flush()
