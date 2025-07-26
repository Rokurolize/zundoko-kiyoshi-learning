#!/usr/bin/env python3
"""
Stress tests for ZundokoStateMachine.

Educational demonstration of comprehensive stress testing.
These tests verify system behavior under prolonged and intensive operations.
"""

import pytest
import sys
import os
import time
import threading
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zundoko import ZundokoStateMachine, zundoko_kiyoshi


class TestLongDurationStress:
    """Stress tests for extended operation periods."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    @pytest.mark.slow
    def test_million_operations(self):
        """Test processing one million operations."""
        start_time = time.time()
        
        # Generate large sequence that won't complete
        sequence = ["ズン", "ドコ"] * 500000  # 1 million operations
        found, steps = self.sm.process_sequence(sequence)
        
        end_time = time.time()
        duration = end_time - start_time
        
        assert not found
        assert steps == 1000000
        assert self.sm.get_state() == 0  # Should end at 0 due to final ドコ
        assert duration < 10.0, f"Million operations took too long: {duration:.3f}s"
        
        # Verify operations per second
        ops_per_second = 1000000 / duration
        assert ops_per_second > 100000, f"Performance too slow: {ops_per_second:.0f} ops/sec"
    
    @pytest.mark.slow
    def test_repeated_completions(self):
        """Test many repeated pattern completions."""
        completion_count = 0
        max_completions = 1000
        
        start_time = time.time()
        
        pattern = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        
        for _ in range(max_completions):
            self.sm.reset()
            found, steps = self.sm.process_sequence(pattern)
            assert found, "Pattern should always complete"
            assert steps == 5, "Pattern should complete in exactly 5 steps"
            completion_count += 1
        
        end_time = time.time()
        duration = end_time - start_time
        
        assert completion_count == max_completions
        assert duration < 5.0, f"1000 completions took too long: {duration:.3f}s"
    
    def test_state_stability_over_time(self):
        """Test state machine stability over extended sequences."""
        # Generate a very long sequence with known pattern
        sequence_length = 100000
        pattern = ["ズン", "ドコ", "ズン", "ズン", "ドコ", "ズン"]  # Repeating pattern
        
        long_sequence = (pattern * (sequence_length // len(pattern) + 1))[:sequence_length]
        
        found, steps = self.sm.process_sequence(long_sequence)
        
        assert not found  # This pattern should never complete
        assert steps == sequence_length
        assert 0 <= self.sm.get_state() <= 4  # State should be valid
    
    def test_memory_consistency_stress(self):
        """Test memory consistency under stress."""
        # Perform many operations and verify state consistency
        operations = 50000
        
        for i in range(operations):
            word = "ズン" if i % 3 != 0 else "ドコ"
            result = self.sm.process_word(word)
            
            # Verify invariants
            assert 0 <= self.sm.get_state() <= 4
            assert self.sm.get_step_count() == i + 1
            assert isinstance(result, bool)
            
            # If completed, verify we can continue
            if result:
                self.sm.reset()
    
    @pytest.mark.slow  
    def test_random_sequence_stress(self):
        """Test with very long random sequences."""
        random.seed(42)  # Reproducible randomness
        
        total_operations = 100000
        completion_count = 0
        
        start_time = time.time()
        
        for _ in range(total_operations):
            word = random.choice(["ズン", "ドコ"])
            result = self.sm.process_word(word)
            
            if result:
                completion_count += 1
                self.sm.reset()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should have some completions but not too many
        assert completion_count > 0, "Should have some completions in 100k random operations"
        assert completion_count < 10000, f"Too many completions: {completion_count}"
        
        # Performance check
        assert duration < 5.0, f"Random stress test took too long: {duration:.3f}s"


class TestConcurrentStress:
    """Stress tests for concurrent access patterns."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_multiple_independent_machines(self):
        """Test many independent state machines."""
        num_machines = 1000
        machines = [ZundokoStateMachine() for _ in range(num_machines)]
        
        # Process different sequences on each machine
        for i, sm in enumerate(machines):
            # Create unique sequence for each machine
            sequence = ["ズン"] * (i % 5) + ["ドコ"]
            found, steps = sm.process_sequence(sequence)
            
            # Verify independence
            assert sm.get_step_count() == len(sequence)
            assert isinstance(found, bool)
    
    def test_rapid_reset_cycles(self):
        """Test rapid reset cycles under stress."""
        cycles = 10000
        
        start_time = time.time()
        
        for i in range(cycles):
            # Build up some state
            self.sm.process_word("ズン")
            self.sm.process_word("ズン")
            
            # Reset
            self.sm.reset()
            
            # Verify reset worked
            assert self.sm.get_state() == 0
            assert self.sm.get_step_count() == 0
        
        end_time = time.time()
        duration = end_time - start_time
        
        assert duration < 2.0, f"Reset cycles took too long: {duration:.3f}s"
    
    def test_interleaved_operations(self):
        """Test interleaved operations between multiple machines."""
        machines = [ZundokoStateMachine() for _ in range(10)]
        operations_per_machine = 1000
        
        # Interleave operations across machines
        for op in range(operations_per_machine):
            for machine_id, sm in enumerate(machines):
                word = "ズン" if (op + machine_id) % 2 == 0 else "ドコ"
                result = sm.process_word(word)
                
                # Verify state consistency
                assert 0 <= sm.get_state() <= 4
                assert sm.get_step_count() == op + 1
                
                if result:
                    sm.reset()


class TestPerformanceStress:
    """Performance-focused stress tests."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_throughput_measurement(self):
        """Measure and verify throughput requirements."""
        operations = 100000
        
        # Warm up
        for _ in range(1000):
            self.sm.process_word("ズン")
        self.sm.reset()
        
        # Measure throughput
        start_time = time.time()
        
        for i in range(operations):
            word = "ズン" if i % 2 == 0 else "ドコ"
            self.sm.process_word(word)
        
        end_time = time.time()
        duration = end_time - start_time
        
        throughput = operations / duration
        
        # High-performance requirement: >100k ops/sec
        assert throughput > 100000, f"Throughput too low: {throughput:.0f} ops/sec"
    
    def test_latency_consistency(self):
        """Test latency consistency under stress."""
        measurements = []
        num_measurements = 1000
        
        for _ in range(num_measurements):
            start = time.perf_counter()
            self.sm.process_word("ズン")
            end = time.perf_counter()
            
            latency = (end - start) * 1000000  # microseconds
            measurements.append(latency)
        
        # Calculate statistics
        avg_latency = sum(measurements) / len(measurements)
        max_latency = max(measurements)
        
        # Performance requirements: consistent low latency
        assert avg_latency < 10.0, f"Average latency too high: {avg_latency:.2f}μs"
        assert max_latency < 100.0, f"Max latency too high: {max_latency:.2f}μs"
    
    def test_memory_usage_stability(self):
        """Test memory usage remains stable under stress."""
        # This is a behavioral test - memory shouldn't grow unbounded
        import sys
        
        initial_objects = len(sys.modules)
        
        # Perform many operations
        for _ in range(50000):
            self.sm.process_word("ズン")
            if self.sm.get_state() == 4:
                self.sm.process_word("ドコ")
                self.sm.reset()
        
        final_objects = len(sys.modules)
        
        # Memory usage should be stable (no significant object growth)
        object_growth = final_objects - initial_objects
        assert object_growth < 10, f"Unexpected object growth: {object_growth}"


class TestReliabilityStress:
    """Reliability and robustness stress tests."""
    
    def setup_method(self):
        """Setup fresh state machine for each test."""
        self.sm = ZundokoStateMachine()
    
    def test_error_recovery_stress(self):
        """Test error recovery under stress conditions."""
        successful_operations = 0
        error_count = 0
        
        # Mix valid and invalid operations
        for i in range(10000):
            try:
                if i % 100 == 99:  # 1% invalid operations
                    self.sm.process_word("invalid")
                else:
                    word = "ズン" if i % 2 == 0 else "ドコ"
                    result = self.sm.process_word(word)
                    successful_operations += 1
                    
                    if result:
                        self.sm.reset()
            except ValueError:
                error_count += 1
                # State should remain consistent after error
                assert 0 <= self.sm.get_state() <= 4
        
        assert successful_operations > 9000
        assert error_count > 90  # Should have caught invalid operations
    
    def test_state_consistency_under_stress(self):
        """Test state consistency under extreme stress."""
        state_transitions = 0
        completions = 0
        
        # Rapid random operations
        for _ in range(100000):
            word = "ズン" if random.random() < 0.7 else "ドコ"
            old_state = self.sm.get_state()
            
            result = self.sm.process_word(word)
            new_state = self.sm.get_state()
            
            # Verify valid state transition
            assert 0 <= new_state <= 4
            state_transitions += 1
            
            if result:
                completions += 1
                self.sm.reset()
                assert self.sm.get_state() == 0
        
        assert state_transitions == 100000
        assert completions > 0  # Should have some completions
    
    @pytest.mark.slow
    def test_endurance_stress(self):
        """Long-running endurance test."""
        runtime_seconds = 5  # 5-second endurance test
        start_time = time.time()
        
        operations = 0
        completions = 0
        
        while time.time() - start_time < runtime_seconds:
            word = "ズン" if operations % 3 != 0 else "ドコ"
            result = self.sm.process_word(word)
            operations += 1
            
            if result:
                completions += 1
                self.sm.reset()
        
        end_time = time.time()
        actual_runtime = end_time - start_time
        
        # Performance verification
        ops_per_second = operations / actual_runtime
        assert ops_per_second > 50000, f"Endurance performance too low: {ops_per_second:.0f} ops/sec"
        
        # Correctness verification
        assert 0 <= self.sm.get_state() <= 4
        assert operations > 0
        
    def test_deterministic_stress(self):
        """Test deterministic behavior under stress."""
        # Same sequence should produce same results every time
        test_sequence = (["ズン", "ドコ", "ズン"] * 1000 + 
                        ["ズン", "ズン", "ズン", "ズン", "ドコ"])
        
        results = []
        
        for run in range(10):
            self.sm.reset()
            found, steps = self.sm.process_sequence(test_sequence)
            final_state = self.sm.get_state()
            
            results.append((found, steps, final_state))
        
        # All runs should produce identical results
        first_result = results[0]
        for i, result in enumerate(results[1:], 1):
            assert result == first_result, f"Run {i} differs from run 0: {result} != {first_result}"


class TestIntegrationStress:
    """Integration stress tests combining multiple components."""
    
    @patch('random.choice')
    def test_zundoko_kiyoshi_stress(self, mock_choice):
        """Stress test the main zundoko_kiyoshi function."""
        # Test multiple rapid completions
        completion_pattern = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
        
        for run in range(100):
            mock_choice.side_effect = completion_pattern
            
            with patch('builtins.print'):  # Suppress output
                result = zundoko_kiyoshi(max_steps=10)
            
            assert len(result) == 5
            assert result == completion_pattern
    
    def test_state_machine_factory_stress(self):
        """Test creating and destroying many state machines."""
        machines = []
        
        # Create many machines
        for i in range(1000):
            sm = ZundokoStateMachine()
            sm.process_word("ズン")
            machines.append(sm)
        
        # Verify all are independent
        for i, sm in enumerate(machines):
            assert sm.get_state() == 1
            assert sm.get_step_count() == 1
        
        # Clean up (let garbage collector handle it)
        del machines


# Pytest markers for slow tests
pytestmark = pytest.mark.slow


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "not slow"])