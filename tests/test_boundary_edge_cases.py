#!/usr/bin/env python3
"""
Boundary value and edge case tests for ZundokoStateMachine.

Educational demonstration of thorough edge case testing.
These tests focus on extreme conditions and boundary values that could cause failures.
"""

import pytest
import sys
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zundoko import ZundokoStateMachine, zundoko_kiyoshi


class TestBoundaryValues:
    """Test boundary values and extreme conditions."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_zero_length_sequences(self):
        """Test handling of zero-length sequences."""
        found, steps = self.sm.process_sequence([])
        assert not found
        assert steps == 0
        assert self.sm.get_state() == 0
        assert self.sm.get_step_count() == 0
    
    def test_single_character_sequences(self):
        """Test minimal single character sequences."""
        # Single ズン
        self.sm.reset()
        result = self.sm.process_word("ズン")
        assert not result
        assert self.sm.get_state() == 1
        
        # Single ドコ
        self.sm.reset()
        result = self.sm.process_word("ドコ")
        assert not result
        assert self.sm.get_state() == 0
    
    def test_maximum_state_boundary(self):
        """Test behavior at maximum state (4)."""
        # Reach state 4
        for _ in range(4):
            self.sm.process_word("ズン")
        
        assert self.sm.get_state() == 4
        
        # Test both possible transitions from state 4
        # Case 1: ドコ completes pattern
        sm_copy1 = ZundokoStateMachine()
        for _ in range(4):
            sm_copy1.process_word("ズン")
        result = sm_copy1.process_word("ドコ")
        assert result
        
        # Case 2: ズン resets to state 1
        sm_copy2 = ZundokoStateMachine()
        for _ in range(4):
            sm_copy2.process_word("ズン")
        result = sm_copy2.process_word("ズン")
        assert not result
        assert sm_copy2.get_state() == 1
    
    def test_minimum_completion_sequence(self):
        """Test the absolute minimum sequence for completion."""
        sequence = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        found, steps = self.sm.process_sequence(sequence)
        assert found
        assert steps == 5
    
    def test_pattern_at_sequence_boundaries(self):
        """Test pattern detection at sequence start and end."""
        # Pattern at very beginning
        sequence = ["ズン", "ズン", "ズン", "ズン", "ドコ", "extra", "words"]
        found, steps = self.sm.process_sequence(sequence)
        assert found
        assert steps == 5
        
        # Pattern at end after disruption
        self.sm.reset()
        sequence = ["ドコ", "ドコ", "ズン", "ズン", "ズン", "ズン", "ドコ"]
        found, steps = self.sm.process_sequence(sequence)
        assert found
        assert steps == 7
    
    def test_large_step_counts(self):
        """Test with very large step counts."""
        # Process 1000 random words
        sequence = ["ズン", "ドコ"] * 500  # Alternating pattern
        found, steps = self.sm.process_sequence(sequence)
        assert not found  # Should never complete with alternating
        assert steps == 1000
        assert self.sm.get_step_count() == 1000
    
    def test_unicode_boundary_conditions(self):
        """Test Unicode string handling at boundaries."""
        # Verify exact Unicode matching
        valid_zun = "ズン"
        valid_doko = "ドコ"
        
        # Test character-by-character composition
        assert len(valid_zun) == 2  # Two Unicode characters
        assert len(valid_doko) == 2  # Two Unicode characters
        
        # Verify our system handles these correctly
        result = self.sm.process_word(valid_zun)
        assert not result
        assert self.sm.get_state() == 1
        
        self.sm.reset()
        result = self.sm.process_word(valid_doko)
        assert not result
        assert self.sm.get_state() == 0


class TestEdgeCases:
    """Test edge cases and corner conditions."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_empty_string_rejection(self):
        """Test rejection of empty strings."""
        with pytest.raises(ValueError, match="Invalid word"):
            self.sm.process_word("")
    
    def test_whitespace_string_rejection(self):
        """Test rejection of whitespace-only strings."""
        whitespace_variants = [" ", "\t", "\n", "\r", "  ", " \t\n "]
        
        for whitespace in whitespace_variants:
            with pytest.raises(ValueError, match="Invalid word"):
                self.sm.process_word(whitespace)
    
    def test_case_sensitivity(self):
        """Test case sensitivity of input validation."""
        case_variants = [
            "zun", "ZUN", "Zun", "ズn", "ズN",
            "doko", "DOKO", "Doko", "ドko", "ドKO"
        ]
        
        for variant in case_variants:
            with pytest.raises(ValueError, match="Invalid word"):
                self.sm.process_word(variant)
    
    def test_mixed_valid_invalid_sequences(self):
        """Test sequences mixing valid and invalid words."""
        # Valid words followed by invalid
        self.sm.process_word("ズン")
        self.sm.process_word("ズン")
        
        with pytest.raises(ValueError):
            self.sm.process_word("invalid")
        
        # State should be preserved despite exception
        assert self.sm.get_state() == 2
        assert self.sm.get_step_count() == 2
    
    def test_pattern_disruption_edge_cases(self):
        """Test edge cases in pattern disruption."""
        # Almost complete pattern disrupted
        sequence = ["ズン", "ズン", "ズン", "ドコ"]  # 3 ズン then ドコ
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert self.sm.get_state() == 0  # Reset by ドコ
        
        # Pattern disrupted at last moment
        self.sm.reset()
        sequence = ["ズン", "ズン", "ズン", "ズン", "ズン"]  # 5 ズン
        found, steps = self.sm.process_sequence(sequence)
        assert not found
        assert self.sm.get_state() == 1  # Reset to 1 by 5th ズン
    
    def test_rapid_state_transitions(self):
        """Test rapid state transitions and cycling."""
        # Rapid cycling through states
        pattern = ["ズン", "ドコ"] * 100  # 100 cycles
        found, steps = self.sm.process_sequence(pattern)
        assert not found
        assert self.sm.get_state() == 0  # Always ends at 0 due to ドコ
    
    def test_multiple_pattern_occurrences(self):
        """Test sequences with multiple pattern occurrences."""
        # Pattern followed by another pattern attempt
        sequence = [
            "ズン", "ズン", "ズン", "ズン", "ドコ",  # First complete pattern
            "ズン", "ズン", "ズン", "ズン", "ドコ"   # Second pattern (shouldn't be reached)
        ]
        
        found, steps = self.sm.process_sequence(sequence)
        assert found
        assert steps == 5  # Should stop at first completion
    
    def test_near_miss_variations(self):
        """Test various near-miss patterns."""
        near_misses = [
            # Too few ズン
            ["ズン", "ドコ"],
            ["ズン", "ズン", "ドコ"],
            ["ズン", "ズン", "ズン", "ドコ"],
            
            # Too many ズン (should reset)
            ["ズン", "ズン", "ズン", "ズン", "ズン", "ドコ"],
            ["ズン", "ズン", "ズン", "ズン", "ズン", "ズン", "ドコ"],
            
            # Interrupted patterns
            ["ズン", "ズン", "ドコ", "ズン", "ズン", "ドコ"],
            ["ズン", "ドコ", "ズン", "ドコ", "ズン", "ドコ"],
        ]
        
        for sequence in near_misses:
            self.sm.reset()
            found, steps = self.sm.process_sequence(sequence)
            assert not found, f"Near miss should not complete: {sequence}"
    
    def test_performance_edge_cases(self):
        """Test performance with edge case inputs."""
        start_time = time.time()
        
        # Very long sequence of alternating pattern
        long_sequence = ["ズン", "ドコ"] * 1000
        found, steps = self.sm.process_sequence(long_sequence)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        assert not found
        assert steps == 2000
        assert processing_time < 1.0, f"Processing took too long: {processing_time:.3f}s"
    
    def test_memory_usage_edge_cases(self):
        """Test memory usage with large inputs."""
        # Large sequence processing - use a number that doesn't result in state 4
        # After n ズン: state = ((n-1) % 4) + 1
        # For 9999 ズン: ((9999-1) % 4) + 1 = (9998 % 4) + 1 = 2 + 1 = 3
        large_sequence = ["ズン"] * 9999 + ["ドコ"]
        found, steps = self.sm.process_sequence(large_sequence)
        
        assert not found  # Should not complete (state 3 + ドコ = reset)
        assert steps == 10000
        assert self.sm.get_state() == 0  # ドコ resets to 0


class TestConcurrencyEdgeCases:
    """Test edge cases related to concurrent access patterns."""
    
    def test_multiple_state_machines_independence(self):
        """Test that multiple state machines are independent."""
        sm1 = ZundokoStateMachine()
        sm2 = ZundokoStateMachine()
        sm3 = ZundokoStateMachine()
        
        # Process different sequences on each
        sm1.process_word("ズン")
        sm2.process_word("ズン")
        sm2.process_word("ズン")
        sm3.process_word("ドコ")
        
        # Verify independence
        assert sm1.get_state() == 1
        assert sm2.get_state() == 2
        assert sm3.get_state() == 0
        
        assert sm1.get_step_count() == 1
        assert sm2.get_step_count() == 2
        assert sm3.get_step_count() == 1
    
    def test_thread_safety_simulation(self):
        """Simulate thread safety concerns (single-threaded test)."""
        def process_sequence_worker(sequence, worker_id):
            """Worker function to process a sequence."""
            sm = ZundokoStateMachine()
            found, steps = sm.process_sequence(sequence)
            return worker_id, found, steps, sm.get_state()
        
        # Simulate concurrent processing with different sequences
        sequences = [
            ["ズン", "ズン", "ズン", "ズン", "ドコ"],  # Should complete
            ["ズン", "ドコ"] * 5,                      # Should not complete
            ["ドコ"] * 10,                            # Should not complete
            ["ズン"] * 10,                            # Should not complete
        ]
        
        results = []
        for i, seq in enumerate(sequences):
            result = process_sequence_worker(seq, i)
            results.append(result)
        
        # Verify expected results
        assert results[0][1] == True   # First sequence completes
        assert results[1][1] == False  # Others don't complete
        assert results[2][1] == False
        assert results[3][1] == False


class TestZundokoKiyoshiFunctionEdgeCases:
    """Test edge cases for the main zundoko_kiyoshi function."""
    
    @patch('random.choice')
    def test_deterministic_completion(self, mock_choice):
        """Test deterministic completion with mocked random."""
        # Mock exact completion sequence
        mock_choice.side_effect = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        
        with patch('builtins.print'):  # Suppress print output
            result = zundoko_kiyoshi(max_steps=10)
        
        assert len(result) == 5
        assert result == ["ズン", "ズン", "ズン", "ズン", "ドコ"]
    
    @patch('random.choice')
    def test_max_steps_boundary(self, mock_choice):
        """Test max_steps boundary condition."""
        # Mock sequence that never completes
        mock_choice.return_value = "ドコ"
        
        with patch('builtins.print'):  # Suppress print output
            result = zundoko_kiyoshi(max_steps=3)
        
        assert len(result) == 3
        assert all(word == "ドコ" for word in result)
    
    def test_unlimited_steps_parameter(self):
        """Test None max_steps parameter (unlimited)."""
        # This is hard to test directly, so we test the parameter handling
        # We'll use a short sequence to avoid infinite loops
        with patch('random.choice', side_effect=["ズン", "ズン", "ズン", "ズン", "ドコ"]):
            with patch('builtins.print'):
                result = zundoko_kiyoshi(max_steps=None)
        
        assert len(result) == 5


class TestExtremeInputs:
    """Test with extreme and unusual inputs."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_unicode_variations(self):
        """Test various Unicode representations."""
        # Test that only exact Unicode matches work
        valid_words = ["ズン", "ドコ"]
        
        for word in valid_words:
            self.sm.reset()
            result = self.sm.process_word(word)
            # Should not raise exception
            assert isinstance(result, bool)
    
    def test_null_like_inputs(self):
        """Test null-like inputs that should be rejected."""
        null_like_inputs = [None, 0, False, [], {}]
        
        for null_input in null_like_inputs:
            with pytest.raises((ValueError, TypeError, AttributeError)):
                self.sm.process_word(null_input)
    
    def test_numeric_inputs(self):
        """Test numeric inputs that should be rejected."""
        numeric_inputs = [0, 1, -1, 3.14, float('inf'), float('-inf')]
        
        for num_input in numeric_inputs:
            with pytest.raises((ValueError, TypeError)):
                self.sm.process_word(num_input)
    
    def test_sequence_with_invalid_elements(self):
        """Test sequence processing with invalid elements."""
        # Valid sequence with invalid element should raise exception
        sequence = ["ズン", "ズン", "invalid", "ズン", "ドコ"]
        
        with pytest.raises(ValueError):
            self.sm.process_sequence(sequence)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])