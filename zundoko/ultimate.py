"""
Ultimate Zundoko implementation using decorator composition.

This demonstrates the beautiful, composable design where features
can be mixed and matched as needed.
"""

from typing import List
import random

from .core import ZundokoStateMachine
from .decorators import (
    with_formal_verification,
    thread_safe,
    fault_tolerant
)


# Create the ultimate implementation by composing decorators
@fault_tolerant
@thread_safe
@with_formal_verification
class UltimateZundoko(ZundokoStateMachine):
    """
    The ultimate Zundoko state machine with all enhancements.
    
    Features:
    - Formal verification of state transitions
    - Thread-safe concurrent execution
    - Fault tolerance with automatic recovery
    """
    pass


def demonstrate_ultimate():
    """Demonstrate the ultimate implementation."""
    print("=== Ultimate Zundoko Demo ===\n")
    
    # Create ultimate machine
    machine = UltimateZundoko()
    
    # Test sequence
    test_words = ["ズン", "ズン", "ズン", "ズン", "ドコ"]
    
    print("1. Basic operation:")
    for word in test_words:
        complete = machine.process_word(word)
        print(f"   {word} -> State: {machine.get_state()}, Complete: {complete}")
    
    # Show formal properties
    print("\n2. Formal verification properties:")
    if hasattr(machine, 'get_formal_properties'):
        props = machine.get_formal_properties()
        for key, value in props.items():
            print(f"   {key}: {value}")
    
    # Show thread safety stats
    print("\n3. Thread safety statistics:")
    if hasattr(machine, 'get_concurrency_stats'):
        stats = machine.get_concurrency_stats()
        for key, value in stats.items():
            print(f"   {key}: {value}")
    
    # Test fault tolerance
    print("\n4. Fault tolerance test:")
    machine.reset()
    if hasattr(machine, 'enable_fault_injection'):
        machine.enable_fault_injection(0.2)  # 20% fault probability
        
        attempts = 0
        completed = False
        while not completed and attempts < 20:
            word = random.choice(["ズン", "ドコ"])
            try:
                completed = machine.process_word(word)
                print(f"   {word} -> State: {machine.get_state()}")
            except Exception as e:
                print(f"   Error handled: {e}")
            attempts += 1
        
        if hasattr(machine, 'get_fault_tolerance_stats'):
            ft_stats = machine.get_fault_tolerance_stats()
            print(f"\n   Fault tolerance stats:")
            for key, value in ft_stats.items():
                print(f"     {key}: {value}")


# Convenience functions for different feature combinations
def create_verified_machine():
    """Create a formally verified state machine."""
    @with_formal_verification
    class VerifiedZundoko(ZundokoStateMachine):
        pass
    return VerifiedZundoko()


def create_concurrent_machine():
    """Create a thread-safe state machine."""
    @thread_safe
    class ConcurrentZundoko(ZundokoStateMachine):
        pass
    return ConcurrentZundoko()


def create_reliable_machine():
    """Create a fault-tolerant state machine."""
    @fault_tolerant
    class ReliableZundoko(ZundokoStateMachine):
        pass
    return ReliableZundoko()


if __name__ == "__main__":
    demonstrate_ultimate()