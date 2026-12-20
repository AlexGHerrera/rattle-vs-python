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


def show(bars, done, micros):
    columns = min(len(bars), 120)
    print(micros, done, *(bars[column * len(bars) // columns] for column in range(columns)), flush=True)


def main():
    """`race.py BARS SEED FRAMES`: the same program as `rattle/race/src/main.rt`, with the same frames."""
    count, state, frames = (int(it) for it in sys.argv[1:])
    state %= 2147483648
    bars = []
    for _ in range(count):
        state = (state * 1103515245 + 12345) % 2147483648
        bars.append(state // 65536 % 1000)
    show(bars, 0, 0)
    nanos = 0
    for frame in range(frames):
        start, end = count * frame // frames, count * (frame + 1) // frames
        clock = time.perf_counter_ns()
        sort_some(bars, start, end)
        nanos += time.perf_counter_ns() - clock
        show(bars, end, nanos // 1000)


if __name__ == "__main__":
    main()
