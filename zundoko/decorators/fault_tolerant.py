"""
Fault tolerance decorator for ZundokoStateMachine.

Adds error recovery, state backup, and fault injection capabilities.
"""

import copy
import random
from typing import Type, Optional, Dict, Any
from dataclasses import dataclass
import time


@dataclass
class StateCheckpoint:
    """Checkpoint for state recovery."""
    pattern_pos: int
    step_count: int
    timestamp: float
    
    @classmethod
    def from_machine(cls, machine) -> 'StateCheckpoint':
        """Create checkpoint from machine state."""
        return cls(
            pattern_pos=machine.pattern_pos,
            step_count=machine.step_count,
            timestamp=time.time()
        )


def fault_tolerant(cls: Type) -> Type:
    """
    Decorator that adds fault tolerance to a state machine.
    
    This decorator:
    - Adds state checkpointing
    - Provides error recovery
    - Enables fault injection for testing
    - Implements retry logic
    """
    
    class FaultTolerant(cls):
        """Enhanced state machine with fault tolerance."""
        
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._checkpoints = []
            self._max_checkpoints = 10
            self._fault_injection_enabled = False
            self._fault_probability = 0.0
            self._faults_injected = 0
            self._faults_recovered = 0
            self._retry_count = 3
        
        def _create_checkpoint(self):
            """Create a state checkpoint."""
            checkpoint = StateCheckpoint.from_machine(self)
            self._checkpoints.append(checkpoint)
            
            # Keep only recent checkpoints
            if len(self._checkpoints) > self._max_checkpoints:
                self._checkpoints.pop(0)
        
        def _restore_checkpoint(self, checkpoint: StateCheckpoint):
            """Restore from checkpoint."""
            self.pattern_pos = checkpoint.pattern_pos
            self.step_count = checkpoint.step_count
            self._faults_recovered += 1
        
        def _maybe_inject_fault(self):
            """Inject fault based on probability."""
            if self._fault_injection_enabled and random.random() < self._fault_probability:
                self._faults_injected += 1
                # Simulate different types of faults
                fault_type = random.choice(['state_corruption', 'exception', 'reset'])
                
                if fault_type == 'state_corruption':
                    # Corrupt state
                    self.pattern_pos = random.randint(0, 10)
                elif fault_type == 'exception':
                    # Raise exception
                    raise RuntimeError("Simulated fault: Random exception")
                elif fault_type == 'reset':
                    # Reset state
                    self.pattern_pos = 0
        
        def process_word(self, word: str) -> bool:
            """Fault-tolerant word processing with retry logic."""
            # Create checkpoint before processing
            if self.step_count % 5 == 0:  # Checkpoint every 5 steps
                self._create_checkpoint()
            
            # Try processing with retry logic
            last_error = None
            for attempt in range(self._retry_count):
                try:
                    # Maybe inject fault
                    self._maybe_inject_fault()
                    
                    # Validate state before processing
                    if not (0 <= self.pattern_pos <= 4):
                        # State corrupted, restore from checkpoint
                        if self._checkpoints:
                            self._restore_checkpoint(self._checkpoints[-1])
                        else:
                            self.reset()
                    
                    # Process word
                    return super().process_word(word)
                    
                except Exception as e:
                    last_error = e
                    # Try to recover
                    if self._checkpoints:
                        self._restore_checkpoint(self._checkpoints[-1])
                    else:
                        self.reset()
                    
                    if attempt < self._retry_count - 1:
                        continue
                    else:
                        raise RuntimeError(f"Failed after {self._retry_count} attempts") from e
            
            return False
        
        def enable_fault_injection(self, probability: float = 0.1):
            """Enable fault injection for testing."""
            self._fault_injection_enabled = True
            self._fault_probability = min(1.0, max(0.0, probability))
        
        def disable_fault_injection(self):
            """Disable fault injection."""
            self._fault_injection_enabled = False
            self._fault_probability = 0.0
        
        def get_fault_tolerance_stats(self) -> Dict[str, Any]:
            """Get fault tolerance statistics."""
            return {
                'checkpoints': len(self._checkpoints),
                'faults_injected': self._faults_injected,
                'faults_recovered': self._faults_recovered,
                'fault_injection_enabled': self._fault_injection_enabled,
                'fault_probability': self._fault_probability,
                'retry_count': self._retry_count
            }
    
    # Preserve original class metadata
    FaultTolerant.__name__ = f"FaultTolerant{cls.__name__}"
    FaultTolerant.__qualname__ = f"FaultTolerant{cls.__qualname__}"
    if cls.__doc__:
        FaultTolerant.__doc__ = cls.__doc__ + "\n\n[Enhanced with fault tolerance]"
    
    return FaultTolerant