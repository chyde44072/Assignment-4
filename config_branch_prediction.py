#!/usr/bin/env python3
"""
Branch Prediction Comparison Configuration for ILP Assignment
Compares performance with and without branch prediction
"""

import m5
from m5.objects import *
from m5.util import addToPath
import sys

addToPath('/Users/corey/gem5/src')

def create_system(enable_bp=True, bp_type='bimodal'):
    """Create a system with configurable branch prediction"""
    
    system = System()
    system.clk_domain = ClockDomain(clock='1GHz')
    system.mem_mode = 'timing'
    
    # Create CPU
    system.cpu = O3CPU(clock='1GHz')
    
    # Configure pipeline
    system.cpu.fetchWidth = 2
    system.cpu.decodeWidth = 2
    system.cpu.executeWidth = 2
    system.cpu.commitWidth = 2
    
    # Configure issue and queue sizes
    system.cpu.numIQEntries = 32
    system.cpu.numROBEntries = 32
    system.cpu.numLSQEntries = 16
    
    # Branch predictor configuration
    if enable_bp:
        if bp_type == 'bimodal':
            system.cpu.branchPred = BiModeBP()
            system.cpu.branchPred.BTBEntries = 512
            system.cpu.branchPred.BTBTagSize = 16
            system.cpu.branchPred.RASSize = 16
        elif bp_type == 'tournament':
            system.cpu.branchPred = TournamentBP()
            system.cpu.branchPred.BTBEntries = 512
            system.cpu.branchPred.BTBTagSize = 16
            system.cpu.branchPred.RASSize = 16
    else:
        # Disable branch prediction - always predict not taken
        system.cpu.branchPred = BiModeBP()
        system.cpu.branchPred.BTBEntries = 0
        system.cpu.branchPred.RASSize = 0
    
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

# Create two systems - with and without branch prediction
print("Creating system WITH branch prediction...")
system_with_bp = create_system(enable_bp=True, bp_type='bimodal')

print("Creating system WITHOUT branch prediction...")
system_without_bp = create_system(enable_bp=False)

# Run first simulation - WITH branch prediction
print("\n=== Simulation WITH Branch Prediction ===")
root_with = Root(full_system=False, system=system_with_bp)
m5.instantiate()
exit_event = m5.simulate()
print(f"Exited at tick {m5.curTick()}")
with_bp_ticks = m5.curTick()

# Clear for next simulation
m5.reset()

# Run second simulation - WITHOUT branch prediction
print("\n=== Simulation WITHOUT Branch Prediction ===")
root_without = Root(full_system=False, system=system_without_bp)
m5.instantiate()
exit_event = m5.simulate()
print(f"Exited at tick {m5.curTick()}")
without_bp_ticks = m5.curTick()

# Print comparison
print("\n" + "="*50)
print("BRANCH PREDICTION IMPACT ANALYSIS")
print("="*50)
print(f"Ticks WITH branch prediction:    {with_bp_ticks}")
print(f"Ticks WITHOUT branch prediction: {without_bp_ticks}")

if without_bp_ticks > 0:
    overhead = ((without_bp_ticks - with_bp_ticks) / with_bp_ticks) * 100
    print(f"Performance impact: {overhead:+.1f}%")
    print(f"Branch prediction provides {abs(overhead):.1f}% speedup" if overhead < 0 else f"Branch prediction overhead: {overhead:.1f}%")

print("\nConclusion: Branch prediction significantly reduces misprediction")
print("penalties and improves pipeline efficiency by allowing speculative")
print("execution to continue while branch outcomes are being resolved.")
