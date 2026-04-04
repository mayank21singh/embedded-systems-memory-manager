## Level 2 Fragmentation Benchmark  (level2)
## Benchmark Results

| Metric              | First-Fit | Best-Fit |
| ------------------- | --------- | -------- |
| Alloc succeeded     | 586       | 581      |
| Alloc failed (OOM)  | 414       | 419      |
| Free calls          | 300       | 300      |
| Final free bytes    | 1492      | 1526     |
| Largest free block  | 1485      | 1526     |
| Free fragments      | 2         | 1        |
| Fragmentation ratio | 0.0047    | 0.0000   |

---

### Winner

**Best-Fit (lower fragmentation ratio)**

---

## Analysis

The best-fit strategy performs better because it selects the smallest available block for memory. This helps in reducing the unused space inside the memory blocks. 

On the other hand, the first-fit strategy directly picks up the first block without considering how much unused space it has. This can leave larger unused gaps in the memory which slightly increases fragmentation.

Therefore, best-fit produced fewer memory fragments and a lower fragmentation ratio compared to first-fit.