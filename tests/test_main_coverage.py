#!/usr/bin/env python3
"""
Test for covering the __main__ block execution.

Educational demonstration of main block testing.
This test ensures the main execution block is covered.
"""

import sys
import os
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_main_block_direct():
    """Test the main block by executing the module directly."""
    # Mock to prevent infinite loop
    with patch('random.choice', side_effect=["ズン", "ズン", "ズン", "ズン", "ドコ"]):
        with patch('builtins.print'):  # Suppress print
            # Import and execute the main section
            import zundoko
            
            # Simulate running as main script
            original_name = zundoko.__name__
            try:
                zundoko.__name__ = "__main__"
                
                # Execute the code that would run in the if __name__ == "__main__": block
                # First import the necessary typing modules for the execution context
                from typing import List, Tuple, Optional
                import random
                
                # Create the proper namespace for execution
                namespace = {
                    '__name__': '__main__',
                    'List': List,
                    'Tuple': Tuple, 
                    'Optional': Optional,
                    'random': random
                }
                
                exec(compile(open("zundoko.py").read(), "zundoko.py", "exec"), namespace)
                
            finally:
                zundoko.__name__ = original_name


if __name__ == "__main__":
    test_main_block_direct()
    print("Main block coverage test completed")