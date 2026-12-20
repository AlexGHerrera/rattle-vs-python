# Rattle vs Python

An experiment with [Rattle](https://github.com/anthropics/rattle), Anthropic's research language whose compiler checks proofs about your code, next to Python.

The page in [`web`](web) runs a live race between them: a server starts both programs when you press the button. It isn't open to the public yet.

## The race

Both languages sort the same bars with the same method, an insertion sort. While Python sorts once, Rattle sorts new bars as often as it can in the same time. In the rematch, Python uses its built-in sort, which is written in C and uses a better method.

| Where | Same method: Rattle's sorts for each of Python's | Rematch: Python's sorts for each of Rattle's |
|---|---|---|
| The page's server, 3 races of each | 137 to 140 (8,000 bars) | 93 to 94 (40,000 bars) |

The gap depends on the processor. On GitHub's runners, Rattle's sort was between 68 and 156 times as fast, over several runs and sizes. [These are one run's times](results/race.json).

Rattle checks a proof that [the sort](rattle/race_sort/src/lib.rt) puts the bars in order without losing or changing any. The program around it, which reads the clock and prints, isn't proved.

The page runs up to 500 races a day, 1,500 a month and 20 a day for each visitor, to stay within a free hosting quota. Past that, it plays [a recorded race](web/public/recorded) and says so. The count is approximate, since it lives in a cache.

## The bugs

A small stock engine in both languages, and [20 bugs](mutants/mutants.py) that were fixed in advance.

| Check | Bugs caught |
|---|---|
| 11 example tests in Python | 10 |
| Property tests in Python, with random cases | 17 or 18, since it depends on the cases |
| Rattle's proofs | 18 |

Rattle missed two bugs in `replay`: one runs transfers backwards, and the other doesn't count those that were refused. Its contract says that no unit appears or disappears, and neither bug breaks that. A proof only covers what somebody wrote down. The example tests caught the first one.

The same person, with Claude, wrote the code, the tests, the contracts and the bugs, so take the counts as an illustration.

## What it costs

[Lines](results/lines.json) that aren't blank or comments:

| | Python | Rattle's code | Contracts and specs | Proofs |
|---|---|---|---|---|
| Sort | 8 | 18 | 16 | 137 |
| Stock engine | 48, and 94 of tests | 80 | 46 | 38 |

The engine is in [`python/stock.py`](python/stock.py) and [`rattle/stock/src/lib.rt`](rattle/stock/src/lib.rt). [The workflows](.github/workflows) run everything on GitHub runners.

Rattle is an unmaintained research preview that has not been security audited. To skip a build of several hours, the workflow uses [an unofficial build of its compiler](https://github.com/blackomw/rattle-prebuilt), pinned by hash.

The code was written with Claude. This project is not affiliated with Anthropic.
