#!/usr/bin/env python3
"""Run the current native-schematic operation checks inside the EDA container."""
import sys
import check_netlist
import verify_operations

if __name__ == '__main__':
    check_netlist.check()
    if len(sys.argv) == 1:
        sys.argv.extend(['selectors', 'operations', 'parallel', 'read', 'matrix', 'comparator', 'mismatch'])
    verify_operations.main()
