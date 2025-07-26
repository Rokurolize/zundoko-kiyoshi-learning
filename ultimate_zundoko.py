#!/usr/bin/env python3
"""
Backward compatibility wrapper for ultimate_zundoko.

The ultimate implementation has been refactored into a clean,
modular design using decorators. This file provides compatibility
for existing code.
"""

# Import the new ultimate implementation
from zundoko.ultimate import UltimateZundoko, demonstrate_ultimate

# For backward compatibility, create an alias
UltimateZundokoStateMachine = UltimateZundoko

# Re-export commonly used items
__all__ = ['UltimateZundokoStateMachine', 'UltimateZundoko', 'demonstrate_ultimate']

# Message for users
def demonstrate_maximum_capability():
    """
    Demonstrates the new beautiful design.
    
    Note: The implementation has been refactored to use a clean
    decorator pattern. See zundoko/ultimate.py for the new design.
    """
    print("Note: Implementation has been refactored to a beautiful modular design!")
    print("See the zundoko package for the new architecture.\n")
    demonstrate_ultimate()


if __name__ == "__main__":
    demonstrate_maximum_capability()