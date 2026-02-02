#!/usr/bin/env python3
"""
Superscalar (Multiple Issue) Configuration for ILP Assignment
Demonstrates performance gains from issuing multiple instructions per cycle
"""

import m5
from m5.objects import *
from m5.util import addToPath

addToPath('/Users/corey/gem5/src')

def create_superscalar_system(width=1):
    """Create a superscalar system with specified issue width"""
    
    system = System()
    system.clk_domain = ClockDomain(clock='1GHz')
    system.mem_mode = 'timing'
    
    # Create CPU
    system.cpu = O3CPU(clock='1GHz')
    
    # Configure pipeline widths - same for all stages to enable multiple issue
    system.cpu.fetchWidth = width
    system.cpu.decodeWidth = width
    system.cpu.executeWidth = width
    system.cpu.commitWidth = width
    system.cpu.squashWidth = width
    
    # Scale queue sizes with width
    system.cpu.numIQEntries = 32 * width
    system.cpu.numROBEntries = 32 * width
    system.cpu.numLSQEntries = 16 * width
    
    # Branch predictor
    system.cpu.branchPred = BiModeBP()
    system.cpu.branchPred.BTBEntries = 512
    system.cpu.branchPred.BTBTagSize = 16
    system.cpu.branchPred.RASSize = 16
    
    # Functional units - multiple for superscalar
    system.cpu.numIntAlu = max(1, width // 2)
    system.cpu.numIntMult = 1
    system.cpu.numIntDiv = 1
    system.cpu.numFpAlu = max(1, width // 2)
    system.cpu.numFpMult = 1
    system.cpu.numFpDiv = 1
    system.cpu.numMemPorts = max(2, width)
    
    # Memory hierarchy
    system.cache_line_size = 64
    
    # L1 Caches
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
    
    # Set up workload
    system.cpu.createThreads()
    system.cpu.workload = Process()
    system.cpu.workload.executable = 'tests/test-progs/hello/bin/x86/linux/hello'
    
    return system

# Test different issue widths
widths = [1, 2, 4, 6]
results = {}

for width in widths:
    print(f"\n=== Simulating {width}-issue Superscalar Processor ===")
    system = create_superscalar_system(width=width)
    root = Root(full_system=False, system=system)
    m5.instantiate()
    exit_event = m5.simulate()
    ticks = m5.curTick()
    results[width] = ticks
    print(f"Completed in {ticks} ticks")
    m5.reset()

# Analysis and reporting
print("\n" + "="*60)
print("SUPERSCALAR PERFORMANCE ANALYSIS")
print("="*60)
print(f"{'Issue Width':<15} {'Ticks':<15} {'vs 1-issue':<15}")
print("-"*60)

baseline = results[1]
for width in sorted(results.keys()):
    ticks = results[width]
    improvement = ((baseline - ticks) / baseline) * 100
    print(f"{width:<15} {ticks:<15} {improvement:+.1f}%")

print("\nKey Observations:")
print("- Superscalar processors achieve higher instruction throughput")
print("- Performance gains come from issuing multiple independent instructions")
print("- Gains are limited by instruction dependencies and resource contention")
print("- Higher issue widths require more complex scheduling hardware")
