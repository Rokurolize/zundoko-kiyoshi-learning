#!/usr/bin/env python3
"""
Property-based tests for ZundokoStateMachine using Hypothesis.

Educational demonstration of property-based testing techniques.
These tests verify mathematical properties that must hold for ALL inputs.
"""

import pytest
import sys
import os
from hypothesis import given, strategies as st, assume, example, settings
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant, Bundle

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zundoko import ZundokoStateMachine


# Strategy for generating valid words
valid_words = st.sampled_from(["ズン", "ドコ"])

# Strategy for generating sequences of valid words
word_sequences = st.lists(valid_words, min_size=0, max_size=1000)

# Strategy for generating the target pattern
target_pattern = st.just(["ズン", "ズン", "ズン", "ズン", "ドコ"])


class TestZundokoProperties:
    """Property-based tests for mathematical invariants."""
    
    @given(word_sequences)
    def test_state_bounds(self, sequence):
        """Property: State must always be between 0 and 4 inclusive."""
        sm = ZundokoStateMachine()
        
        for word in sequence:
            sm.process_word(word)
            state = sm.get_state()
            assert 0 <= state <= 4, f"State {state} out of bounds after word '{word}'"
    
    @given(word_sequences)
    def test_step_count_accuracy(self, sequence):
        """Property: Step count must equal number of words processed."""
        sm = ZundokoStateMachine()
        
        for i, word in enumerate(sequence):
            sm.process_word(word)
            assert sm.get_step_count() == i + 1, \
                f"Step count mismatch at step {i+1}: expected {i+1}, got {sm.get_step_count()}"
    
    @given(word_sequences)
    def test_deterministic_behavior(self, sequence):
        """Property: Same sequence must produce same results (determinism)."""
        sm1 = ZundokoStateMachine()
        sm2 = ZundokoStateMachine()
        
        result1 = None
        result2 = None
        
        for word in sequence:
            result1 = sm1.process_word(word)
            result2 = sm2.process_word(word)
            
            assert sm1.get_state() == sm2.get_state(), \
                f"Determinism violation: different states for same input"
            assert result1 == result2, \
                f"Determinism violation: different results for same input"
    
    @given(target_pattern)
    def test_target_pattern_always_completes(self, pattern):
        """Property: The exact target pattern must always complete."""
        sm = ZundokoStateMachine()
        
        for word in pattern[:-1]:
            result = sm.process_word(word)
            assert not result, f"Pattern completed prematurely on word '{word}'"
        
        # Last word should complete the pattern
        result = sm.process_word(pattern[-1])
        assert result, "Target pattern did not complete"
    
    @given(st.lists(st.just("ズン"), min_size=1, max_size=3))
    def test_incomplete_zun_sequences(self, zun_sequence):
        """Property: Sequences with fewer than 4 ズン cannot complete."""
        sm = ZundokoStateMachine()
        
        for word in zun_sequence:
            result = sm.process_word(word)
            assert not result, f"Pattern should not complete with only {len(zun_sequence)} ズン"
        
        # Adding ドコ should not complete either
        result = sm.process_word("ドコ")
        assert not result, "Pattern should not complete with insufficient ズン"
    
    @given(st.lists(st.just("ドコ"), min_size=1, max_size=100))
    def test_only_doko_never_completes(self, doko_sequence):
        """Property: Sequences of only ドコ can never complete."""
        sm = ZundokoStateMachine()
        
        for word in doko_sequence:
            result = sm.process_word(word)
            assert not result, "Pattern should never complete with only ドコ"
            assert sm.get_state() == 0, "State should remain 0 with only ドコ"
    
    @given(st.lists(st.just("ズン"), min_size=5, max_size=100))
    def test_excess_zun_behavior(self, zun_sequence):
        """Property: ズン after 4th position should reset properly."""
        sm = ZundokoStateMachine()
        
        for i, word in enumerate(zun_sequence):
            result = sm.process_word(word)
            assert not result, "ズン-only sequence should never complete"
            
            # State should cycle: 1,2,3,4,1,2,3,4,...
            expected_state = ((i + 1 - 1) % 4) + 1 if i >= 3 else i + 1
            assert sm.get_state() == expected_state, \
                f"Unexpected state at position {i}: expected {expected_state}, got {sm.get_state()}"
    
    @given(word_sequences.filter(lambda seq: len(seq) > 0))
    def test_process_sequence_consistency(self, sequence):
        """Property: process_sequence should equal sequential process_word calls."""
        sm1 = ZundokoStateMachine()
        sm2 = ZundokoStateMachine()
        
        # Method 1: process_sequence
        found1, steps1 = sm1.process_sequence(sequence)
        
        # Method 2: sequential process_word
        found2 = False
        steps2 = 0
        for word in sequence:
            steps2 += 1
            if sm2.process_word(word):
                found2 = True
                break
        
        if not found2:
            steps2 = len(sequence)
        
        assert found1 == found2, "process_sequence and process_word results differ"
        assert steps1 == steps2, "Step counts differ between methods"
        assert sm1.get_state() == sm2.get_state(), "Final states differ"
    
    @given(word_sequences, st.integers(min_value=0, max_value=10))
    def test_reset_invariant(self, sequence, reset_points):
        """Property: Reset should always return to initial state."""
        sm = ZundokoStateMachine()
        
        # Process some words
        for word in sequence[:reset_points]:
            sm.process_word(word)
        
        # Reset and verify
        sm.reset()
        assert sm.get_state() == 0, "Reset did not return to initial state"
        assert sm.get_step_count() == 0, "Reset did not clear step count"
    
    @given(st.text().filter(lambda x: x not in ["ズン", "ドコ"]))
    def test_invalid_input_rejection(self, invalid_word):
        """Property: All invalid words must be rejected."""
        assume(invalid_word not in ["ズン", "ドコ"])
        sm = ZundokoStateMachine()
        
        with pytest.raises(ValueError, match="Invalid word"):
            sm.process_word(invalid_word)
    
    @settings(max_examples=1000)
    @given(word_sequences.filter(lambda seq: "ズンズンズンズンドコ" not in "".join(seq)))
    def test_non_matching_sequences_never_complete(self, sequence):
        """Property: Sequences without exact pattern should never complete."""
        # Filter out sequences that might contain the pattern
        sequence_str = "".join(sequence)
        assume("ズンズンズンズンドコ" not in sequence_str)
        
        sm = ZundokoStateMachine()
        found, _ = sm.process_sequence(sequence)
        assert not found, f"Non-matching sequence completed: {sequence}"


class ZundokoStateMachineRules(RuleBasedStateMachine):
    """Rule-based state machine testing for complex property verification."""
    
    def __init__(self):
        super().__init__()
        self.sm = ZundokoStateMachine()
        self.word_history = []
        self.completed = False
    
    words = Bundle("words")
    
    @rule(target=words, word=valid_words)
    def add_word(self, word):
        """Add a word to the state machine."""
        if not self.completed:
            result = self.sm.process_word(word)
            self.word_history.append(word)
            
            if result:
                self.completed = True
                # Verify completion pattern
                assert len(self.word_history) >= 5
                assert self.word_history[-5:] == ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        
        return word
    
    @rule()
    def reset_machine(self):
        """Reset the state machine."""
        self.sm.reset()
        self.word_history = []
        self.completed = False
    
    @invariant()
    def state_is_valid(self):
        """State must always be valid."""
        assert 0 <= self.sm.get_state() <= 4
    
    @invariant()
    def step_count_matches_history(self):
        """Step count must match word history."""
        assert self.sm.get_step_count() == len(self.word_history)
    
    @invariant()
    def completion_implies_pattern(self):
        """If completed, must have correct pattern at end."""
        if self.completed and len(self.word_history) >= 5:
            assert self.word_history[-5:] == ["ズン", "ズン", "ズン", "ズン", "ドコ"]


class TestZundokoAdvancedProperties:
    """Advanced property-based tests for complex scenarios."""
    
    @given(st.lists(st.just("ズン"), min_size=4, max_size=4), 
           st.lists(valid_words, min_size=0, max_size=10))
    def test_four_zun_then_sequence(self, four_zun, subsequent):
        """Property: Four ズン followed by any sequence has predictable behavior."""
        sm = ZundokoStateMachine()
        
        # Process exactly 4 ズン
        for word in four_zun:
            result = sm.process_word(word)
            assert not result
        
        assert sm.get_state() == 4
        
        # First subsequent word determines outcome
        if subsequent:
            first_word = subsequent[0]
            result = sm.process_word(first_word)
            
            if first_word == "ドコ":
                assert result, "Should complete with ドコ after 4 ズン"
            else:  # first_word == "ズン"
                assert not result, "Should not complete with ズン after 4 ズン"
                assert sm.get_state() == 1, "Should reset to state 1 with ズン after 4 ズン"
    
    @example(["ズン", "ズン", "ズン", "ズン", "ドコ"])
    @example(["ドコ", "ズン", "ズン", "ズン", "ズン", "ドコ"])
    @example(["ズン", "ドコ", "ズン", "ズン", "ズン", "ズン", "ドコ"])
    @given(word_sequences.filter(lambda seq: len(seq) >= 5))
    def test_first_completion_is_correct(self, sequence):
        """Property: First completion must be at correct pattern."""
        sm = ZundokoStateMachine()
        completion_index = None
        
        for i, word in enumerate(sequence):
            if sm.process_word(word):
                completion_index = i
                break
        
        if completion_index is not None:
            # Verify the pattern at completion
            pattern_start = max(0, completion_index - 4)
            completion_pattern = sequence[pattern_start:completion_index + 1]
            
            # Find the actual 5-word pattern that completed
            if len(completion_pattern) >= 5:
                assert completion_pattern[-5:] == ["ズン", "ズン", "ズン", "ズン", "ドコ"]


# Rule-based testing
TestStateMachine = ZundokoStateMachineRules.TestCase


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--hypothesis-show-statistics"])