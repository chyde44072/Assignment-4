#!/usr/bin/env python3
"""
Simultaneous Multithreading (SMT) Configuration for ILP Assignment
Demonstrates how multiple threads share processor resources
"""

import m5
from m5.objects import *
from m5.util import addToPath

addToPath('/Users/corey/gem5/src')

def create_smt_system(num_threads=1):
    """Create a system with Simultaneous Multithreading support"""
    
    system = System()
    system.clk_domain = ClockDomain(clock='1GHz')
    system.mem_mode = 'timing'
    
    # Create CPU with SMT capability
    system.cpu = O3CPU(clock='1GHz', numThreads=num_threads)
    
    # Configure pipeline widths
    system.cpu.fetchWidth = 2
    system.cpu.decodeWidth = 2
    system.cpu.executeWidth = 2
    system.cpu.commitWidth = 2
    
    # Scale resources for multithreading
    system.cpu.numIQEntries = 32 * max(1, num_threads)
    system.cpu.numROBEntries = 32 * max(1, num_threads)
    system.cpu.numLSQEntries = 16 * max(1, num_threads)
    
    # Branch predictor
    system.cpu.branchPred = BiModeBP()
    system.cpu.branchPred.BTBEntries = 512
    system.cpu.branchPred.BTBTagSize = 16
    system.cpu.branchPred.RASSize = 16
    
    # Memory hierarchy
    system.cache_line_size = 64
    
    # L1 Caches (shared among threads)
    system.cpu.icache = L1Cache()
    system.cpu.icache.size = '32kB'
    system.cpu.icache.assoc = 2
    
    system.cpu.dcache = L1Cache()
    system.cpu.dcache.size = '32kB'
    system.cpu.dcache.assoc = 2
    
    system.cpu.icache_port = system.cpu.icache.cpu_side
    system.cpu.dcache_port = system.cpu.dcache.cpu_side
    
    # Memory bus
    system.membus = SystemXBar()
    system.cpu.icache.mem_side = system.membus.cpu_side_ports
    system.cpu.dcache.mem_side = system.membus.cpu_side_ports
    
    # Main memory
    system.mem_ctrl = DDR3_1600_x64()
    system.mem_ctrl.dram.range = AddrRange('256MB')
    system.membus.mem_side_ports = system.mem_ctrl.port
    
    system.system_port = system.membus.cpu_side_ports
    
    # Set up workload(s)
    system.cpu.createThreads()
    
    # Load same binary for all threads
    binary = 'tests/test-progs/hello/bin/x86/linux/hello'
    for tid in range(num_threads):
        system.cpu.workload[tid] = Process()
        system.cpu.workload[tid].executable = binary
    
    return system

# Test different thread counts
thread_counts = [1, 2, 4]
results = {}

for num_threads in thread_counts:
    print(f"\n=== Simulating {num_threads}-thread SMT Processor ===")
    system = create_smt_system(num_threads=num_threads)
    root = Root(full_system=False, system=system)
    m5.instantiate()
    exit_event = m5.simulate()
    ticks = m5.curTick()
    results[num_threads] = ticks
    print(f"Completed in {ticks} ticks")
    m5.reset()

# Analysis
print("\n" + "="*60)
print("SIMULTANEOUS MULTITHREADING (SMT) ANALYSIS")
print("="*60)
print(f"{'Thread Count':<15} {'Ticks':<15} {'vs 1-thread':<15}")
print("-"*60)

baseline = results[1]
for num_threads in sorted(results.keys()):
    ticks = results[num_threads]
    improvement = ((baseline - ticks) / baseline) * 100
    print(f"{num_threads:<15} {ticks:<15} {improvement:+.1f}%")

print("\nSMT Resource Utilization:")
print("- Instruction queues are shared, reducing per-thread capacity")
print("- Register files may be partitioned or shared (architecture dependent)")
print("- Cache ports become a bottleneck with multiple threads")
print("- Branch mispredictions from one thread can squash other threads")

print("\nBenefits of SMT:")
print("- Hides latency by switching to other threads")
print("- Improves overall system throughput")
print("- Reduces resource utilization gaps during cache misses")

print("\nLimitations of SMT:")
print("- Contention for shared resources (functional units, caches)")
print("- Per-thread performance may decrease")
print("- Synchronization complexity increases")
