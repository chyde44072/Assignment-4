#!/usr/bin/env python3
"""
Simple gem5 Pipeline Configuration for ILP Assignment
Simulates a basic 5-stage pipeline (Fetch, Decode, Execute, Memory, Writeback)
"""

import m5
from m5.objects import *
from m5.util import addToPath
import os

# Increase the hit latency of the branch predictor
addToPath('/Users/corey/gem5/src')

# Create system
system = System()
system.clk_domain = ClockDomain(clock='1GHz')
system.mem_mode = 'timing'

# Create CPU - Simple O3CPU with basic pipeline
system.cpu = O3CPU(clock='1GHz')

# Configure basic pipeline parameters
system.cpu.fetchWidth = 1           # Fetch 1 instruction per cycle
system.cpu.decodeWidth = 1          # Decode 1 instruction per cycle
system.cpu.executeWidth = 1         # Execute 1 instruction per cycle
system.cpu.commitWidth = 1          # Commit 1 instruction per cycle
system.cpu.squashWidth = 1          # Squash 1 instruction per cycle

# Functional units for 5-stage pipeline
system.cpu.numIQEntries = 16        # Instruction queue size
system.cpu.numROBEntries = 16       # Reorder buffer size
system.cpu.numLSQEntries = 8        # Load/Store queue entries

# Simpler branch predictor for basic pipeline
system.cpu.branchPred = BiModeBP()
system.cpu.branchPred.BTBEntries = 256
system.cpu.branchPred.BTBTagSize = 16
system.cpu.branchPred.RASSize = 8
system.cpu.branchPred.instShiftAmt = 1

# Create memory system
system.cache_line_size = 64         # 64-byte cache lines

# L1 I-Cache
system.cpu.icache = L1Cache()
system.cpu.icache.size = '16kB'
system.cpu.icache.assoc = 2

# L1 D-Cache
system.cpu.dcache = L1Cache()
system.cpu.dcache.size = '16kB'
system.cpu.dcache.assoc = 2

# Connect caches to CPU
system.cpu.icache_port = system.cpu.icache.cpu_side
system.cpu.dcache_port = system.cpu.dcache.cpu_side

# Create memory bus
system.membus = SystemXBar()
system.cpu.icache.mem_side = system.membus.cpu_side_ports
system.cpu.dcache.mem_side = system.membus.cpu_side_ports

# Create main memory
system.mem_ctrl = DDR3_1600_x64()
system.mem_ctrl.dram.range = AddrRange('256MB')
system.membus.mem_side_ports = system.mem_ctrl.port

# Set up system memory
system.system_port = system.membus.cpu_side_ports

# Set process and benchmark
binary = 'tests/test-progs/hello/bin/x86/linux/hello'
system.cpu.createThreads()
system.cpu.workload = Process()
system.cpu.workload.executable = binary

# Instantiate system
root = Root(full_system=False, system=system)
m5.instantiate()

# Run simulation
exit_event = m5.simulate()
print(f'Exited at tick {m5.curTick()} because {exit_event.getCause()}')

# Print statistics
print("\n=== Pipeline Simulation Statistics ===")
print(f"Total Instructions Executed: {system.cpu.cpi}")
print(f"System Ticks: {m5.curTick()}")

# Calculate and display metrics
total_instructions = system.cpu.cpi
total_ticks = m5.curTick()

if total_ticks > 0:
    ipc = total_instructions / (total_ticks / 1000)  # Adjust for GHz
    print(f"Instructions Per Cycle (IPC): {ipc:.2f}")
    print(f"Average Latency: {total_ticks / total_instructions:.2f} cycles")
