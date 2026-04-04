# Level 1: Static Memory Pool Allocator

## Overview

In this level, I implemented a basic memory manager for a simulated embedded system with 64 KB RAM.
We manage memory manually without use of any operating system or built-in memory allocator.

The RAM is divided into fixed-size blocks of 64 bytes, giving a total of 1024 blocks.

## How the Design Works

I used a simple and clear approach:

* A `bytearray` represents the actual memory.
* Create a list called `free_blocks` keeps track of which blocks are free or used.
* Create a dictionary called `alloc_map` stores allocation details (pointer → number of blocks).

This setup makes it easy to allocate and free memory correctly.

---

## Allocation Strategy (`mem_alloc`)

* Using the requested size (in bytes) we calculate the number of blocks required.
* Then using code we finds the first set of continuous free blocks (First-Fit strategy).
* These blocks are marked as used.
* And at last a pointer ptr (starting address) is returned.

---

## Deallocation (`mem_free`)

* The pointer is checked in `alloc_map` to ensure it is valid.
* The corresponding blocks are marked as free again.
* All the entries are removed from `alloc_map`.

This prevents invalid frees and double-free errors.

---

## Memory Tracking

* `free_blocks` shows which blocks are free or occupied.
* `alloc_map` helps us to track how many blocks were allocated for each pointer.

Together, they ensure correct memory management.

---

## Example (Conceptual)

If 100 bytes are requested:

* It requires 2 blocks (since each block is 64 bytes).
* The allocator finds 2 continuous free blocks and assigns them.

---
## Benchmark Output

### mem_dump() Output (Sample)

```
######..............................
```

In this representation:

* `#` indicates allocated blocks
* `.` indicates free blocks

---


## mem_stats() Output

```
{
  "total_free_bytes": 65280
}
```

This shows how much memory is currently free.

---

## Testing

The implementation was tested using the provided stress test file.

All tests passed successfully:

* Random allocation/free test (500 calls)
* Double-free protection
* Invalid pointer handling
* Alignment check

---

## Conclusion

This implementation provides a simple and correct memory allocator using fixed-size blocks.
It focuses on correctness and clarity, which is important for embedded systems.

---