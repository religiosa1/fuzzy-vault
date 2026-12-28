#!/usr/bin/env python3
"""Time whole fuzzy-vault runs, including process startup and reading the notes.

usage: scripts/bench.py VAULT [QUERY...]
"""

import statistics
import subprocess
import sys
import time

RUNS = 200


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    vault, *queries = sys.argv[1:]
    print(f"{RUNS} runs each, ms\n{'query':<16}{'median':>8}{'p95':>8}")
    for query in queries or ["", "a", "а", "linux", "Linux", "сервис"]:
        times = []
        for _ in range(RUNS):
            start = time.perf_counter()
            subprocess.run(
                ["fuzzy-vault", "--", vault, query],
                stdout=subprocess.PIPE,
                check=True,
            )
            times.append((time.perf_counter() - start) * 1000)
        p95 = statistics.quantiles(times, n=20)[-1]
        print(f"{query!r:<16}{statistics.median(times):>8.1f}{p95:>8.1f}")


if __name__ == "__main__":
    main()
