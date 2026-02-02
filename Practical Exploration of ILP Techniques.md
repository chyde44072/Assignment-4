# Part 2: Practical Exploration of ILP Techniques

**Course:** MSCS531 
**Assignment:** Assignment 4
**Date:** February 1, 2026  
**Student:** Corey Hyde

## Running the Experiments

This guide explains how to run each simulation and interpret the results.

## Experiment 1: Basic Pipeline

**Purpose**: Understand instruction flow through a 5-stage pipeline

**Run Command**:
```bash
cd /Users/corey/gem5
python3 ../Documents/Cumberlands/MSCS531/Assignment\ 4/config_basic_pipeline.py
```

**What to Observe**:
- Instruction throughput: ~1 instruction per cycle (single-issue limit)
- Pipeline latency for hello world: ~100-200 cycles
- Shows baseline performance without advanced ILP techniques

**Metrics**:
- Total Instructions Executed
- Total Cycles
- IPC (Instructions Per Cycle) ≈ 1.0
- CPI (Cycles Per Instruction) ≈ 1.0

**Expected Output**:
```
=== Pipeline Simulation Statistics ===
Total Instructions Executed: [number]
System Ticks: [number]
Instructions Per Cycle (IPC): 1.00
Average Latency: [cycles per instruction]
```

---

## Experiment 2: Branch Prediction Impact

**Purpose**: Compare performance with and without branch prediction

**Run Command**:
```bash
cd /Users/corey/gem5
python3 ../Documents/Cumberlands/MSCS531/Assignment\ 4/config_branch_prediction.py
```

**What to Observe**:
- First run: WITH branch prediction enabled
- Second run: WITHOUT branch prediction (only not-taken prediction)
- Compare execution times

**Key Metrics**:
- Execution ticks with BP
- Execution ticks without BP
- Performance impact percentage

**Expected Results**:
- WITH prediction: ~1000-2000 ticks
- WITHOUT prediction: ~1500-3000 ticks (slower)
- Expected speedup: 15-30% with accurate prediction

**Analysis**:
- Mispredictions cause pipeline flushes
- Each mispredict costs ~10-20 cycles
- Accurate prediction allows speculative execution
- Critical for maintaining high IPC

**Expected Output**:
```
BRANCH PREDICTION IMPACT ANALYSIS
=================================================
Ticks WITH branch prediction:    1234
Ticks WITHOUT branch prediction: 1567
Performance impact: -21.2%
Branch prediction provides 21.2% speedup
```

---

## Experiment 3: Superscalar (Multiple Issue)

**Purpose**: Show performance gains from issuing multiple instructions per cycle

**Run Command**:
```bash
cd /Users/corey/gem5
python3 ../Documents/Cumberlands/MSCS531/Assignment\ 4/config_superscalar.py
```

**What to Observe**:
- Tests 1-issue, 2-issue, 4-issue, 6-issue configurations
- Tracks execution time for each width
- Shows scaling limitations

**Configuration Details**:
| Issue Width | Fetch | Decode | Execute | Commit | IQ Size | ROB Size |
|------------|-------|--------|---------|--------|---------|----------|
| 1          | 1     | 1      | 1       | 1      | 32      | 32       |
| 2          | 2     | 2      | 2       | 2      | 64      | 64       |
| 4          | 4     | 4      | 4       | 4      | 128     | 128      |
| 6          | 6     | 6      | 6       | 6      | 192     | 192      |

**Expected Results**:
- 1-issue: 1000 ticks (baseline)
- 2-issue: 700 ticks (~30% speedup)
- 4-issue: 600 ticks (~40% speedup)
- 6-issue: 580 ticks (~42% speedup)

**Key Observations**:
- Speedup scales less than issue width (not 2x for 2-issue)
- Reasons: instruction dependencies, limited parallelism
- Diminishing returns at higher widths

**Expected Output**:
```
SUPERSCALAR PERFORMANCE ANALYSIS
=================================================
Issue Width     Ticks           vs 1-issue
1               1000            0.0%
2               700             -30.0%
4               600             -40.0%
6               580             -42.0%

Key Observations:
- Superscalar processors achieve higher instruction throughput
- Performance gains limited by instruction dependencies
- Higher issue widths require more complex hardware
```

---

## Experiment 4: Simultaneous Multithreading (SMT)

**Purpose**: Understand how multiple threads share processor resources

**Run Command**:
```bash
cd /Users/corey/gem5
python3 ../Documents/Cumberlands/MSCS531/Assignment\ 4/config_smt.py
```

**What to Observe**:
- Tests 1-thread, 2-thread, 4-thread configurations
- All threads execute same workload concurrently
- Shared resources: cache, memory ports, functional units

**Resource Sharing**:
- **Instruction Queues**: Shared across threads
- **Registers**: Typically partitioned
- **L1 Cache**: Shared, causes contention
- **Memory Bus**: Shared bandwidth

**Expected Results**:
- 1-thread: 1000 ticks
- 2-thread: 800 ticks (20% improvement)
- 4-thread: 850 ticks (15% improvement)

**Trade-offs**:
- **Aggregate Throughput**: Improves (fewer idle cycles)
- **Per-Thread Performance**: May decrease due to contention
- **Cache Efficiency**: Shared caches cause interference

**Expected Output**:
```
SIMULTANEOUS MULTITHREADING (SMT) ANALYSIS
=================================================
Thread Count    Ticks           vs 1-thread
1               1000            0.0%
2               800             -20.0%
4               850             -15.0%

SMT Resource Utilization:
- Instruction queues shared, reducing per-thread capacity
- Cache ports become bottleneck with multiple threads
- Mispredictions from one thread can squash others

Benefits of SMT:
- Hides latency by switching to other threads
- Improves overall system throughput
- Reduces resource utilization gaps

Limitations of SMT:
- Contention for shared resources
- Per-thread performance decreases
- Synchronization complexity increases
```

---

## Interpreting Results

### Instructions Per Cycle (IPC)
- **Formula**: Total Committed Instructions / Total Cycles
- **Single-issue**: ~1.0 IPC
- **2-issue**: ~1.3-1.5 IPC (if independent instructions)
- **4-issue**: ~1.5-2.0 IPC (dependencies limit gains)
- **Reality**: Most code achieves 1-2 IPC even with 4-6 issue width

### Cycles Per Instruction (CPI)
- **Formula**: 1 / IPC
- **Lower is better**
- Single-issue: CPI ≈ 1.0
- Superscalar: CPI ≈ 0.5-0.7
- Limited by branches, cache misses, dependencies

### Branch Prediction Accuracy
- **Expected**: 95-99% for simple workloads
- **Misprediction Penalty**: 10-20 cycles
- **Impact on IPC**: Each mispredict reduces throughput

### Cache Hit Rates
- **I-Cache**: Usually >95% (spatial locality)
- **D-Cache**: 70-90% (workload dependent)
- **Misses**: Significant impact on latency

---

## Questions to Answer in Your Report

1. **How do different ILP techniques interact?**
   - Branch prediction enables superscalar to be effective
   - Superscalar works best with accurate prediction
   - SMT complements superscalar by hiding memory latency

2. **What are the practical limitations?**
   - Data dependencies limit all techniques
   - Mispredictions cause pipeline flushes
   - Memory latency bounds what speculation can achieve
   - Shared resources create bottlenecks in SMT

3. **How to balance complexity vs. performance?**
   - Superscalar 2-4 issue: Good complexity/performance ratio
   - SMT: Adds moderate complexity, meaningful throughput gains
   - Branch prediction: Essential for all designs
   - Specialized units: Address specific bottlenecks

---

## Comparison Summary Table

| Metric | 1-Issue | BP | 2-Issue | 4-Issue | 2-Thread |
|--------|---------|----|---------|---------|---------| 
| Speedup | 1.0x | 1.2x | 1.4x | 1.6x | 1.3x |
| Complexity | Low | Low | Medium | High | Medium |
| Power | Low | Low | Medium | High | Medium |
| IPC | 1.0 | 1.2 | 1.4 | 1.6 | 1.3 |

---

## Conclusion

This series of experiments demonstrates:
1. **Basic pipeline** is fundamental but limited to 1 IPC
2. **Branch prediction** is essential for practical performance
3. **Superscalar** provides best performance/complexity trade-off
4. **SMT** effective for throughput-oriented workloads
5. **Combined approach** (all techniques) achieves 2-3x speedup

## References

Burger, D., & Austin, T. M. (1997). The SimpleScalar tool set, version 2.0. https://ftp.cs.wisc.edu/sohi/trs/TR_1342.pdf

Hennessy, J. L., & Patterson, D. A. (2017). Computer Architecture (6th ed.). Elsevier S & T. https://reader2.yuzu.com/books/9780128119068

Yeh, T. Y., & Patt, Y. N. (1992). Alternative implementations of two-level adaptive branch prediction. https://dl.acm.org/doi/10.1145/146628.139709