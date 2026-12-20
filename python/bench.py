"""`bench.py MOVES`: build a random day in a warehouse of 1,000 slots, replay it, and print the result and the time."""

import sys
import time

from stock import replay

SLOTS = 1000


def main():
    count = int(sys.argv[1])
    state = 42

    def draw():
        nonlocal state
        state = (state * 1103515245 + 12345) % 2147483648
        return state // 65536

    moves = [(draw() % 3, draw() % SLOTS, draw() % SLOTS, draw() % 100) for _ in range(count)]
    stock = [1000] * SLOTS
    start = time.perf_counter()
    received, shipped, refused = replay(stock, moves)
    micros = int((time.perf_counter() - start) * 1e6)
    check = 0
    for cell in stock:
        check = (check * 31 + cell) % 1000000007
    print(received, shipped, refused, check)
    print(micros, file=sys.stderr)


main()
