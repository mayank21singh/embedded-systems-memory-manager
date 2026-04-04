"""
MEMSIM — Level 2 Fragmentation Benchmark
==========================================
Run against your Level 2 implementation to produce the fragmentation report
required in your README.

Usage:
    python level2_benchmark.py

Expected output
---------------
  Strategy: first_fit
    Alloc calls succeeded : 412
    Free calls            : 500
    Final free bytes      : 58320
    Largest free block    : 8192
    Free fragments        : 47
    Fragmentation ratio   : 0.860

  Strategy: best_fit
    ...

  Winner: best_fit  (lower fragmentation ratio wins)

Your README must include this table and a paragraph explaining WHY one
strategy outperformed the other on this workload.
"""

import random
import importlib
import sys
import os

SEED = 99   # fixed — do not change

SUBMISSION = "level2"
try:
    m = importlib.import_module(SUBMISSION)
except ModuleNotFoundError:
    print(f"ERROR: Cannot import '{SUBMISSION}'.")
    sys.exit(1)

MIN_ALLOC = m.MIN_ALLOC
MAX_ALLOC = m.MAX_ALLOC


def run_benchmark(strategy: str, seed: int = SEED) -> dict:
    """
    Workload: 1000 operations.
    - Odd steps: allocate a SMALL block (4–128 bytes)
    - Even steps: allocate a LARGE block (512–4096 bytes)
    - Every third step after step 100: free the oldest live pointer
    """
    rng = random.Random(seed)
    m.mem_init()

    live_ptrs = []
    alloc_ok = alloc_fail = free_count = 0

    for step in range(1000):
        if step % 2 == 1:
            size = rng.randint(4, 128)      # small
        else:
            size = rng.randint(512, 4096)   # large

        ptr = m.mem_alloc(size, task_id=0, strategy=strategy)
        if ptr == -1:
            alloc_fail += 1
        else:
            alloc_ok += 1
            live_ptrs.append(ptr)

        # Free the oldest allocation every third step after step 100
        if step > 100 and step % 3 == 0 and live_ptrs:
            m.mem_free(live_ptrs.pop(0))
            free_count += 1

    stats = m.mem_stats()

    return {
        "strategy"          : strategy,
        "alloc_succeeded"   : alloc_ok,
        "alloc_failed"      : alloc_fail,
        "free_calls"        : free_count,
        "total_free_bytes"  : stats["total_free_bytes"],
        "largest_free_block": stats["largest_free_block"],
        "num_free_fragments": stats["num_free_fragments"],
        "fragmentation_ratio": stats["fragmentation_ratio"],
    }


def print_result(r: dict) -> None:
    print(f"\n  Strategy: {r['strategy']}")
    print(f"    Alloc succeeded   : {r['alloc_succeeded']}")
    print(f"    Alloc failed (OOM): {r['alloc_failed']}")
    print(f"    Free calls        : {r['free_calls']}")
    print(f"    Final free bytes  : {r['total_free_bytes']}")
    print(f"    Largest free block: {r['largest_free_block']}")
    print(f"    Free fragments    : {r['num_free_fragments']}")
    print(f"    Fragmentation ratio: {r['fragmentation_ratio']:.4f}")


if __name__ == "__main__":
    print("=" * 60)
    print(f"MEMSIM — Level 2 Fragmentation Benchmark  (module: {SUBMISSION})")
    print("=" * 60)

    ff = run_benchmark("first_fit")
    bf = run_benchmark("best_fit")

    print_result(ff)
    print_result(bf)

    print("\n" + "-" * 60)
    winner = "first_fit" if ff["fragmentation_ratio"] <= bf["fragmentation_ratio"] else "best_fit"
    diff   = abs(ff["fragmentation_ratio"] - bf["fragmentation_ratio"])
    print(f"  Winner: {winner}  (delta = {diff:.4f})")
    print()
    print("  Copy the table above into your README and add a paragraph")
    print("  explaining WHY the winning strategy performed better on")
    print("  this alternating small/large workload.")