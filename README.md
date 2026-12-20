# Rattle vs Python

An experiment with [Rattle](https://github.com/anthropics/rattle), Anthropic's research language whose compiler checks proofs about your code, next to Python.

**Work in progress: there are no Rattle results yet.**

- **The race** (coming): both languages sort the same bars with the same algorithm, live on a server.
- **The bugs**: a small stock engine in both languages, and [20 bugs](mutants/mutants.py) that were fixed in advance. How many do ordinary tests, property tests and proofs each catch?

The engine is in [`python/stock.py`](python/stock.py) and [`rattle/stock/src/lib.rt`](rattle/stock/src/lib.rt). [The workflow](.github/workflows/experiment.yml) runs everything on a GitHub runner.

Rattle is an unmaintained research preview that has not been security audited. To skip a build of several hours, the workflow uses [an unofficial build of its compiler](https://github.com/blackomw/rattle-prebuilt), pinned by hash.

The code was written with Claude. This project is not affiliated with Anthropic.
