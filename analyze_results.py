#!/usr/bin/env python3
"""
Analysis Script for ILP Assignment Results
Parses gem5 statistics and generates performance reports
"""

import os
import re
from pathlib import Path

class Gem5Stats:
    """Parse and analyze gem5 statistics files"""
    
    def __init__(self, stats_file):
        self.stats_file = stats_file
        self.data = {}
        self.parse_stats()
    
    def parse_stats(self):
        """Parse gem5 stats.txt file"""
        if not os.path.exists(self.stats_file):
            print(f"Warning: {self.stats_file} not found")
            return
        
        with open(self.stats_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or line.startswith('---'):
                    continue
                
                # Parse lines in format: stat_name value
                match = re.match(r'(\S+)\s+(\S+)', line)
                if match:
                    name, value = match.groups()
                    try:
                        # Try to convert to float
                        self.data[name] = float(value)
                    except ValueError:
                        self.data[name] = value
    
    def get_metric(self, metric_name):
        """Get a specific metric value"""
        return self.data.get(metric_name, None)
    
    def get_ipc(self):
        """Calculate Instructions Per Cycle"""
        committed = self.get_metric('system.cpu.committedInsts')
        cycles = self.get_metric('system.cpu.numCycles')
        if committed and cycles and cycles > 0:
            return committed / cycles
        return None
    
    def get_cpi(self):
        """Calculate Cycles Per Instruction"""
        ipc = self.get_ipc()
        if ipc and ipc > 0:
            return 1.0 / ipc
        return None
    
    def print_summary(self):
        """Print summary statistics"""
        print(f"IPC: {self.get_ipc():.3f}" if self.get_ipc() else "IPC: N/A")
        print(f"CPI: {self.get_cpi():.3f}" if self.get_cpi() else "CPI: N/A")
        
        bp_correct = self.get_metric('system.cpu.branchPred.lookups')
        bp_misses = self.get_metric('system.cpu.branchPred.misses')
        if bp_correct and bp_misses:
            accuracy = ((bp_correct - bp_misses) / bp_correct) * 100
            print(f"Branch Prediction Accuracy: {accuracy:.1f}%")
        
        # Cache statistics
        icache_misses = self.get_metric('system.cpu.icache.overall_misses::total')
        dcache_misses = self.get_metric('system.cpu.dcache.overall_misses::total')
        if icache_misses:
            print(f"I-Cache Misses: {icache_misses:.0f}")
        if dcache_misses:
            print(f"D-Cache Misses: {dcache_misses:.0f}")


def main():
    """Analyze simulation results"""
    
    print("ILP Assignment - Results Analysis")
    print("="*60)
    
    # Check for stats files
    stats_files = {
        'Basic Pipeline': 'm5out/stats.txt',
        'Branch Prediction': 'm5out/stats.txt',
        'Superscalar': 'm5out/stats.txt',
        'SMT': 'm5out/stats.txt',
    }
    
    print("\nLooking for statistics files...")
    print("\nNote: After running each configuration, stats will be in m5out/stats.txt")
    print("Copy and rename files to compare results across different runs.")
    
    # Example analysis
    print("\n" + "="*60)
    print("Example Performance Metrics to Track:")
    print("="*60)
    print("1. Instructions Per Cycle (IPC)")
    print("2. Cycles Per Instruction (CPI)")
    print("3. Branch Prediction Accuracy")
    print("4. Cache Hit/Miss Rates")
    print("5. Pipeline Stall Cycles")
    print("6. Resource Utilization (ALUs, FPUs, Memory Ports)")


if __name__ == '__main__':
    main()
