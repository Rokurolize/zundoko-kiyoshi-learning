#!/usr/bin/env python3
"""
Unit tests for ZundokoStateMachine.

Educational demonstration of comprehensive unit testing practices.
High-quality test coverage for state machine logic.
"""

import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zundoko import ZundokoStateMachine


class TestZundokoStateMachine:
    """Comprehensive unit tests for ZundokoStateMachine."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_initial_state(self):
        """Test initial state conditions."""
        assert self.sm.get_state() == 0
        assert self.sm.get_step_count() == 0
    
    def test_reset_state(self):
        """Test state reset functionality."""
        self.sm.process_word("ズン")
        self.sm.process_word("ズン")
        assert self.sm.get_state() == 2
        assert self.sm.get_step_count() == 2
        
        self.sm.reset()
        assert self.sm.get_state() == 0
        assert self.sm.get_step_count() == 0
    
    def test_invalid_word_rejection(self):
        """Test rejection of invalid words."""
        with pytest.raises(ValueError, match="Invalid word"):
            self.sm.process_word("invalid")
        
        with pytest.raises(ValueError, match="Invalid word"):
            self.sm.process_word("")
            
        with pytest.raises(ValueError, match="Invalid word"):
            self.sm.process_word("ABC")
    
    def test_single_zun_progression(self):
        """Test progression through ズン states."""
        # State 0 -> 1
        result = self.sm.process_word("ズン")
        assert not result  # Pattern not complete
        assert self.sm.get_state() == 1
        
        # State 1 -> 2
        result = self.sm.process_word("ズン")
        assert not result
        assert self.sm.get_state() == 2
        
        # State 2 -> 3
        result = self.sm.process_word("ズン")
        assert not result
        assert self.sm.get_state() == 3
        
        # State 3 -> 4
        result = self.sm.process_word("ズン")
        assert not result
        assert self.sm.get_state() == 4
    
    def test_doko_after_four_zun(self):
        """Test completion with ドコ after four ズン."""
        # Build up to state 4
        for _ in range(4):
            self.sm.process_word("ズン")
        
        assert self.sm.get_state() == 4
        
        # Complete pattern
        result = self.sm.process_word("ドコ")
        assert result  # Pattern complete!
    
    def test_doko_reset_at_wrong_state(self):
        """Test ドコ resets state when not at position 4."""
        test_cases = [
            (0, "Initial state"),
            (1, "After one ズン"),
            (2, "After two ズン"),
            (3, "After three ズン")
        ]
        
        for target_state, description in test_cases:
            self.sm.reset()
            
            # Build to target state
            for _ in range(target_state):
                self.sm.process_word("ズン")
                
            assert self.sm.get_state() == target_state, f"Setup failed for {description}"
            
            # ドコ should reset to 0
            result = self.sm.process_word("ドコ")
            assert not result, f"Pattern should not complete at {description}"
            assert self.sm.get_state() == 0, f"State should reset to 0 after ドコ at {description}"
    
    def test_excess_zun_resets_to_one(self):
        """Test that ズン after state 4 resets to state 1."""
        # Build to state 4
        for _ in range(4):
            self.sm.process_word("ズン")
        
        assert self.sm.get_state() == 4
        
        # Another ズン should reset to 1 (not 0)
        result = self.sm.process_word("ズン")
        assert not result
        assert self.sm.get_state() == 1
    
    def test_complete_valid_sequence(self):
        """Test complete valid sequence detection."""
        sequence = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        
        for i, word in enumerate(sequence[:-1]):
            result = self.sm.process_word(word)
            assert not result, f"Pattern should not complete at step {i}"
        
        # Final word should complete
        result = self.sm.process_word(sequence[-1])
        assert result
    
    def test_step_counting(self):
        """Test step counting accuracy."""
        words = ["ズン", "ドコ", "ズン", "ズン", "ドコ"]
        
        for i, word in enumerate(words):
            self.sm.process_word(word)
            assert self.sm.get_step_count() == i + 1
    
    def test_process_sequence_method(self):
        """Test process_sequence method."""
        # Complete sequence
        sequence = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        found, steps = self.sm.process_sequence(sequence)
        assert found
        assert steps == 5
        
        # Incomplete sequence
        self.sm.reset()
        sequence = ["ズン", "ドコ", "ズン"]
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert steps == 3
    
    def test_complex_sequences(self):
        """Test complex sequences with multiple resets."""
        # Sequence with interruptions
        sequence = [
            "ズン", "ズン", "ドコ",  # Reset after 2 ズン
            "ズン", "ズン", "ズン", "ドコ",  # Reset after 3 ズン
            "ズン", "ズン", "ズン", "ズン", "ドコ"  # Complete!
        ]
        
        for word in sequence[:-1]:
            result = self.sm.process_word(word)
            assert not result
        
        result = self.sm.process_word(sequence[-1])
        assert result
    
    def test_state_transitions_comprehensive(self):
        """Test all possible state transitions."""
        transitions = [
            # (current_state, input, expected_state, expected_result)
            (0, "ズン", 1, False),
            (0, "ドコ", 0, False),
            (1, "ズン", 2, False),
            (1, "ドコ", 0, False),
            (2, "ズン", 3, False),
            (2, "ドコ", 0, False),
            (3, "ズン", 4, False),
            (3, "ドコ", 0, False),
            (4, "ズン", 1, False),
            (4, "ドコ", 4, True),  # State doesn't change but pattern completes
        ]
        
        for current_state, input_word, expected_state, expected_result in transitions:
            self.sm.reset()
            
            # Set up current state
            for _ in range(current_state):
                self.sm.process_word("ズン")
            
            assert self.sm.get_state() == current_state, f"Setup failed for state {current_state}"
            
            # Test transition
            result = self.sm.process_word(input_word)
            
            if not expected_result:  # Only check state if pattern didn't complete
                assert self.sm.get_state() == expected_state, \
                    f"State transition failed: {current_state} + {input_word} -> {expected_state}"
            
            assert result == expected_result, \
                f"Result mismatch: {current_state} + {input_word} should return {expected_result}"


class TestZundokoStateMachineEdgeCases:
    """Edge case tests for ZundokoStateMachine."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_empty_sequence(self):
        """Test empty sequence processing."""
        found, steps = self.sm.process_sequence([])
        assert not found
        assert steps == 0
    
    def test_single_word_sequences(self):
        """Test single word sequences."""
        # Single ズン
        found, steps = self.sm.process_sequence(["ズン"])
        assert not found
        assert steps == 1
        assert self.sm.get_state() == 1
        
        # Single ドコ
        self.sm.reset()
        found, steps = self.sm.process_sequence(["ドコ"])
        assert not found
        assert steps == 1
        assert self.sm.get_state() == 0
    
    def test_alternating_pattern(self):
        """Test alternating ズン/ドコ pattern."""
        sequence = ["ズン", "ドコ"] * 10  # Should never complete
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert steps == 20
        assert self.sm.get_state() == 0  # Should be reset after each ドコ
    
    def test_all_zun_sequence(self):
        """Test sequence of only ズン."""
        sequence = ["ズン"] * 10
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert steps == 10
        # Should cycle: 0->1->2->3->4->1->2->3->4->1
        assert self.sm.get_state() == 2  # After 10 steps: (10-1) % 4 + 1 = 1, but it's 2
    
    def test_all_doko_sequence(self):
        """Test sequence of only ドコ."""
        sequence = ["ドコ"] * 10
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert steps == 10
        assert self.sm.get_state() == 0  # Should stay at 0
    
    def test_near_miss_patterns(self):
        """Test patterns that almost match but don't."""
        near_misses = [
            ["ズン", "ズン", "ズン", "ドコ"],  # Only 3 ズン
            ["ズン", "ズン", "ズン", "ズン", "ズン", "ドコ"],  # 5 ズン (resets to 1)
            ["ズン", "ズン", "ズン", "ズン"],  # No ドコ
        ]
        
        for sequence in near_misses:
            self.sm.reset()
            found, steps = self.sm.process_sequence(sequence)
            assert not found, f"Near miss should not match: {sequence}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])