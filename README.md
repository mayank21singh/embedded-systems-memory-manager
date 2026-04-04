# Embedded Systems Memory Manager
**Developed as part of Hackrush 2026 (IIT Gandhinagar) — focusing on low-level memory management concepts**

A custom memory manager built from scratch to simulate a 64KB embedded system.
This project demonstrates how memory allocation, fragmentation, and optimization work at a low level.

---

## Features

* Static memory allocator (Level 1)
* Dynamic memory allocator with headers (Level 2)
* First-fit and Best-fit strategies
* Fragmentation tracking and analysis
* Stress testing and benchmarking

---

## 📁 Project Structure

```
embedded-systems-memory-manager/
│
├── level1/
│   ├── level1.py
│   ├── level1_stress_test.py
│   └── README.md
│
├── level2/
│   ├── level2.py
│   ├── level2_stress_test.py
│   └── README.md
│
├── .gitignore
└── README.md
```

---

## Learning

* How memory allocation works internally
* Difference between first-fit and best-fit strategies
* How fragmentation occurs in memory
* Importance of coalescing and block splitting
* Real-world system-level problem solving

---

## Benchmark Insight

Best-fit strategy performed better than first-fit by reducing fragmentation.
This shows how allocation strategy impacts memory efficiency in real systems.
