"""GET /api/race?kind=same&seed=7: run a race now, and stream it.

One program sorts some bars once. After each bit of its work, the other gets as much time, and sorts new bars as many
times as it can. They take turns, so that neither takes processor time from the other.

Lines: `frame MICROS DONE HEIGHTS...` from the first, and `laps COUNT` from the second.

There are only so many races a day and a month, because each takes seconds of a free quota of processor time. Past
that, the answer is 429, and the page plays a recorded race.
"""

import datetime
import hashlib
import os
import pathlib
import random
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
    "same": (PYTHON, RATTLE, "8000", 120),  # The same method in both.
    "builtin": (RATTLE, PYTHON, "40000", 60),  # Python's own sort, which is written in C.
    "slow": (RATTLE, None, "8000", 120),  # Just the frames of one sort, to play them slowly.
}

# A race takes up to 7 s of processor time, so a month's races take less than 3 of the plan's 4 hours.
RACES = {"%Y-%m-%d": 500, "%Y-%m": 1500}
VISITS = 20  # A day, for each address.


def allowed(cache, kind, address, now):
    """Whether this race may run, and if so, count it.

    The cache keeps serving an old value for a while after it's overwritten, so a total in it would lag behind. Instead,
    each race takes tickets with random numbers, which are written once. When few are left, some races are refused early.
    """
    day = f"{now:%Y-%m-%d}"
    # The address itself isn't kept.
    visitor = hashlib.sha256(f"{day} {address}".encode()).hexdigest()
    draws = [(f"visitor {visitor}", VISITS, VISITS)]
    if kind != "slow":  # One sort by Rattle takes milliseconds.
        draws += [(now.strftime(period), races, 4) for period, races in RACES.items()]
    tickets = []
    for name, count, tries in draws:
        drawn = (f"ticket {name} {number}" for number in random.sample(range(count), tries))
        ticket = next((it for it in drawn if not cache.get(it)), None)
        if not ticket:
            return False
        tickets.append(ticket)
    for ticket in tickets:
        cache.set(ticket, 1, {"ttl": 32 * 86400})
    return True


def may_run(kind, address):
    if not os.environ.get("VERCEL"):
        return True  # On a developer's computer.
    try:
        from vercel.cache import RuntimeCache
        return allowed(RuntimeCache(namespace="race", strict=True), kind, address, datetime.datetime.now(datetime.timezone.utc))
    except Exception as error:  # Without a count, there would be no limit.
        print("no count of the races:", repr(error), file=sys.stderr)
        return False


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
        if not may_run(kind, self.headers.get("x-real-ip", "")):
            self.send_error(429, "no live races left for today")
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
