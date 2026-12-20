"""Insertion sort, one step at a time, so that a race can show the bars while they move."""

import sys
import time


def insert(bars, end):
    """Bars before `end` are in order. Move the one at `end` to its place."""
    i = end
    while i > 0 and bars[i - 1] > bars[i]:
        bars[i - 1], bars[i] = bars[i], bars[i - 1]
        i -= 1


def sort_some(bars, start, end):
    """Bars before `start` are in order. Put those before `end` in order too."""
    for next_bar in range(start, end):
        insert(bars, next_bar)


def random_bars(count, state):
    bars = []
    for _ in range(count):
        state = (state * 1103515245 + 12345) % 2147483648
        bars.append(state // 65536 % 1000)
    return bars, state


def show(bars, done, nanos):
    columns = min(len(bars), 120)
    print(nanos // 1000, done, *(bars[column * len(bars) // columns] for column in range(columns)), flush=True)


def step(count, state, frames):
    """Sort once. Each line of input buys about one part in `frames` of the work, and gets a frame back."""
    bars, _ = random_bars(count, state)
    show(bars, 0, 0)
    nanos = start = 0
    for frame in range(1, frames + 1):
        # The work grows with the square of the bars in order.
        end = start
        while end < count and end * end * frames < count * count * frame:
            end += 1
        if not sys.stdin.readline():
            return
        clock = time.perf_counter_ns()
        sort_some(bars, start, end)
        nanos += time.perf_counter_ns() - clock
        show(bars, end, nanos)
        start = end


def laps(count, state):
    """Sort new bars again and again with Python's own sort. Each line of input is the microseconds that it may have
    spent so far, and gets back how many sorts fit in them."""
    nanos = done = 0
    while budget := sys.stdin.readline():
        while nanos <= int(budget) * 1000:
            bars, state = random_bars(count, state)
            clock = time.perf_counter_ns()
            bars.sort()
            nanos += time.perf_counter_ns() - clock
            done += 1
        print(done - 1, flush=True)  # The last one ended too late.


if __name__ == "__main__":
    mode, *numbers = sys.argv[1:]
    {"step": step, "laps": laps}[mode](*map(int, numbers))
