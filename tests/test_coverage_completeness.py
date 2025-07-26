#!/usr/bin/env python3
"""
Test for 100% code coverage of zundoko.py

Educational demonstration of achieving complete code coverage.
This test ensures every line of code is executed and tested.
"""

import pytest
import sys
import os
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestCoverageCompleteness:
    """Tests to achieve 100% code coverage."""
    
    def test_main_block_execution(self):
        """Test the main block execution to achieve 100% coverage."""
        # Import the module
        import zundoko
        
        # Mock random.choice to ensure quick completion
        with patch('random.choice') as mock_choice:
            mock_choice.side_effect = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
            
            # Mock print to suppress output
            with patch('builtins.print'):
                # Directly call the main function that would be called in __main__
                result = zundoko.zundoko_kiyoshi()
                
                # Verify expected behavior
                assert len(result) == 5
                assert result == ["ズン", "ズン", "ズン", "ズン", "ドコ"]
    
    def test_zundoko_kiyoshi_without_max_steps(self):
        """Test zundoko_kiyoshi function without max_steps parameter."""
        import zundoko
        
        # Mock to ensure completion
        with patch('random.choice') as mock_choice:
            mock_choice.side_effect = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
            
            with patch('builtins.print'):
                # Call without max_steps (None)
                result = zundoko.zundoko_kiyoshi(max_steps=None)
                
                assert len(result) == 5
                assert result == ["ズン", "ズン", "ズン", "ズン", "ドコ"]
    
    def test_all_state_machine_methods(self):
        """Test all methods of ZundokoStateMachine for complete coverage."""
        import zundoko
        
        sm = zundoko.ZundokoStateMachine()
        
        # Test all methods
        assert sm.get_state() == 0
        assert sm.get_step_count() == 0
        
        # Test reset
        sm.process_word("ズン")
        sm.reset()
        assert sm.get_state() == 0
        assert sm.get_step_count() == 0
        
        # Test process_word with both valid inputs
        result = sm.process_word("ズン")
        assert not result
        assert sm.get_state() == 1
        
        result = sm.process_word("ドコ")
        assert not result
        assert sm.get_state() == 0
        
        # Test process_sequence
        sequence = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        sm.reset()
        found, steps = sm.process_sequence(sequence)
        assert found
        assert steps == 5
        
        # Test error handling
        sm.reset()
        with pytest.raises(ValueError):
            sm.process_word("invalid")
    
    def test_all_code_paths(self):
        """Test all code paths in the state machine logic."""
        import zundoko
        
        sm = zundoko.ZundokoStateMachine()
        
        # Test each state transition explicitly
        # State 0 -> 1 with ズン
        result = sm.process_word("ズン")
        assert not result and sm.get_state() == 1
        
        # State 1 -> 2 with ズン
        result = sm.process_word("ズン")
        assert not result and sm.get_state() == 2
        
        # State 2 -> 3 with ズン
        result = sm.process_word("ズン")
        assert not result and sm.get_state() == 3
        
        # State 3 -> 4 with ズン
        result = sm.process_word("ズン")
        assert not result and sm.get_state() == 4
        
        # State 4 -> completion with ドコ
        result = sm.process_word("ドコ")
        assert result  # Should complete
        
        # Test state 4 -> 1 with ズン (reset path)
        sm.reset()
        for _ in range(4):
            sm.process_word("ズン")
        assert sm.get_state() == 4
        
        result = sm.process_word("ズン")  # This should reset to state 1
        assert not result and sm.get_state() == 1
        
        # Test ドコ reset from various states
        sm.reset()
        sm.process_word("ズン")  # State 1
        result = sm.process_word("ドコ")
        assert not result and sm.get_state() == 0
        
        sm.process_word("ズン")
        sm.process_word("ズン")  # State 2
        result = sm.process_word("ドコ")
        assert not result and sm.get_state() == 0
        
        # Test from state 0 with ドコ
        result = sm.process_word("ドコ")
        assert not result and sm.get_state() == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])