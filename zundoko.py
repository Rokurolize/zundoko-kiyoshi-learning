#!/usr/bin/env python3
"""
Backward compatibility wrapper for the new zundoko package.

This file maintains compatibility with existing code that imports
from the old zundoko.py file. All functionality has been moved
to the new modular package structure.
"""

# Import from the new package structure
from zundoko import ZundokoStateMachine
from zundoko.core import zundoko_kiyoshi

# Re-export for backward compatibility
__all__ = ['ZundokoStateMachine', 'zundoko_kiyoshi']

# For backward compatibility with direct execution
if __name__ == "__main__":
    zundoko_kiyoshi()
