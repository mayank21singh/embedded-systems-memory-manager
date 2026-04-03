"""
MEMSIM — Level 1 Stress Test
==============================
Run this against your starter_harness.py to verify your allocator.

Usage:
    python level1_stress_test.py

The test imports your submission as a module.
Place this file in the same directory as your level1.py (or starter_harness.py).

Pass criteria
-------------
- Zero incorrect frees
- Zero out-of-bounds writes
- All returned pointers are valid (>= HEADER_SIZE, < DEVICE_RAM, 4-byte aligned)
- mem_free returns False for invalid pointers
- RAM is fully recoverable after freeing all allocations
"""

import random
import importlib
import sys
import os

SEED = 42  # fixed seed — results must be reproducible

# ── Import team submission ────────────────────────────────────────────────────
SUBMISSION = "level1"
try:
    m = importlib.import_module(SUBMISSION)
except ModuleNotFoundError:
    print(f"ERROR: Cannot import '{SUBMISSION}'. Set MEMSIM_MODULE env var to your filename (without .py).")
    sys.exit(1)

DEVICE_RAM  = m.DEVICE_RAM
HEADER_SIZE = m.HEADER_SIZE
ALIGNMENT   = m.ALIGNMENT
MIN_ALLOC   = m.MIN_ALLOC
MAX_ALLOC   = m.MAX_ALLOC

# ── Test runner ───────────────────────────────────────────────────────────────

def run_stress_test(n_calls: int = 500, seed: int = SEED) -> dict:
    rng = random.Random(seed)
    m.mem_init()

    live_ptrs = []          # list of currently allocated pointers
    errors = []
    alloc_count = free_count = 0

    for step in range(n_calls):
        action = rng.choice(["alloc", "alloc", "free"])   # bias toward alloc

        if action == "alloc" or len(live_ptrs) == 0:
            size = rng.randint(MIN_ALLOC, MAX_ALLOC)
            ptr  = m.mem_alloc(size, task_id=1)

            if ptr == -1:
                continue  # OOM is acceptable

            # Validate pointer
            if ptr < HEADER_SIZE:
                errors.append(f"Step {step}: mem_alloc returned ptr={ptr} below HEADER_SIZE")
            elif ptr >= DEVICE_RAM:
                errors.append(f"Step {step}: mem_alloc returned ptr={ptr} >= DEVICE_RAM")
            elif ptr % ALIGNMENT != 0:
                errors.append(f"Step {step}: mem_alloc returned unaligned ptr={ptr}")
            else:
                # Write a canary pattern into the usable region
                # (capped to 8 bytes so we don't overflow into the next header)
                canary_len = min(size, 8)
                for i in range(canary_len):
                    m.ram[ptr + i] = (ptr + i) & 0xFF
                live_ptrs.append((ptr, size, canary_len))
                alloc_count += 1

        elif live_ptrs:
            idx = rng.randrange(len(live_ptrs))
            ptr, size, canary_len = live_ptrs.pop(idx)

            # Verify canary before freeing
            for i in range(canary_len):
                expected = (ptr + i) & 0xFF
                actual   = m.ram[ptr + i]
                if actual != expected:
                    errors.append(
                        f"Step {step}: canary corrupted at ram[{ptr+i}] "
                        f"expected 0x{expected:02X} got 0x{actual:02X}"
                    )

            ok = m.mem_free(ptr)
            if not ok:
                errors.append(f"Step {step}: mem_free({ptr}) returned False for a live pointer")
            free_count += 1

    # Free all remaining pointers
    for ptr, size, canary_len in live_ptrs:
        ok = m.mem_free(ptr)
        if not ok:
            errors.append(f"Cleanup: mem_free({ptr}) returned False")

    # After freeing everything, stats should show nearly all RAM free
    stats = m.mem_stats()
    # Allow for one header's worth of overhead
    if stats["total_free_bytes"] < DEVICE_RAM - HEADER_SIZE * 2:
        errors.append(
            f"After full cleanup, only {stats['total_free_bytes']} bytes free "
            f"(expected close to {DEVICE_RAM}). Possible leak or coalescing bug."
        )

    return {
        "alloc_calls"  : alloc_count,
        "free_calls"   : free_count,
        "errors"       : errors,
        "passed"       : len(errors) == 0,
    }


def run_double_free_test() -> dict:
    """mem_free on an already-freed pointer must return False, not crash."""
    m.mem_init()
    errors = []
    ptr = m.mem_alloc(64, task_id=0)
    if ptr == -1:
        return {"passed": False, "errors": ["mem_alloc returned -1 on fresh heap"]}
    m.mem_free(ptr)
    result = m.mem_free(ptr)   # double free
    if result is not False:
        errors.append(f"Double-free of ptr={ptr} returned {result} instead of False")
    return {"passed": len(errors) == 0, "errors": errors}


def run_invalid_ptr_test() -> dict:
    """mem_free on a completely bogus pointer must return False."""
    m.mem_init()
    errors = []
    for bad_ptr in [-1, 0, 3, DEVICE_RAM, DEVICE_RAM + 100]:
        result = m.mem_free(bad_ptr)
        if result is not False:
            errors.append(f"mem_free({bad_ptr}) returned {result} instead of False")
    return {"passed": len(errors) == 0, "errors": errors}


def run_alignment_test() -> dict:
    """All returned pointers must be ALIGNMENT-byte aligned."""
    m.mem_init()
    errors = []
    for size in [4, 5, 7, 8, 13, 64, 100, 255, 256, 1000, 4096]:
        ptr = m.mem_alloc(size, task_id=0)
        if ptr != -1 and ptr % ALIGNMENT != 0:
            errors.append(f"mem_alloc({size}) returned unaligned ptr={ptr}")
        if ptr != -1:
            m.mem_free(ptr)
    return {"passed": len(errors) == 0, "errors": errors}


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print(f"MEMSIM — Level 1 Stress Test   (module: {SUBMISSION})")
    print("=" * 60)

    tests = [
        ("500-call random stress test",  run_stress_test),
        ("Double-free protection",       run_double_free_test),
        ("Invalid pointer rejection",    run_invalid_ptr_test),
        ("Alignment guarantee",          run_alignment_test),
    ]

    total_pass = 0
    all_errors = []

    for name, fn in tests:
        result = fn()
        status = "PASS" if result["passed"] else "FAIL"
        print(f"  [{status}] {name}")
        if not result["passed"]:
            for e in result["errors"]:
                print(f"         -> {e}")
            all_errors.extend(result["errors"])
        else:
            total_pass += 1

    print("-" * 60)
    print(f"Results: {total_pass}/{len(tests)} tests passed")

    if all_errors:
        print(f"\n{len(all_errors)} error(s) found. Fix them before submitting.")
        sys.exit(1)
    else:
        print("\nAll tests passed. Level 1 stress test complete.")