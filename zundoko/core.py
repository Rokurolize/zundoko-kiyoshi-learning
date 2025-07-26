"""
Core Zundoko state machine implementation.

This module contains the single source of truth for the Zundoko Kiyoshi
pattern detection logic. All enhancements are added via decorators.
"""

from typing import List, Tuple, Optional
import random


class ZundokoStateMachine:
    """
    State machine for detecting "ズンズンズンズンドコ" pattern.
    
    This is the core implementation that can be enhanced with decorators
    for formal verification, thread safety, fault tolerance, etc.
    """
    
    def __init__(self):
        """Initialize state machine."""
        self.pattern_pos = 0
        self.step_count = 0
    
    def reset(self):
        """Reset state machine to initial state."""
        self.pattern_pos = 0
        self.step_count = 0
    
    def process_word(self, word: str) -> bool:
        """
        Process a single word and update state.
        
        Args:
            word: Either "ズン" or "ドコ"
            
        Returns:
            True if pattern is complete, False otherwise
            
        Raises:
            ValueError: If word is not "ズン" or "ドコ"
        """
        if word not in ("ズン", "ドコ"):
            raise ValueError(f"Invalid word: {word}. Must be 'ズン' or 'ドコ'")
        
        self.step_count += 1
        
        if word == "ズン":
            if self.pattern_pos < 4:
                self.pattern_pos += 1
            else:
                # Already at 4, stay at 4 (or could reset to 1)
                self.pattern_pos = 1
        elif word == "ドコ":
            if self.pattern_pos == 4:
                # Pattern complete!
                return True
            # Reset pattern
            self.pattern_pos = 0
        
        return False
    
    def get_state(self) -> int:
        """Get current state position."""
        return self.pattern_pos
    
    def get_step_count(self) -> int:
        """Get number of steps processed."""
        return self.step_count
    
    def process_sequence(self, sequence: List[str]) -> Tuple[bool, int]:
        """
        Process a sequence of words.
        
        Args:
            sequence: List of words to process
            
        Returns:
            Tuple of (pattern_found, steps_to_completion)
        """
        for i, word in enumerate(sequence):
            if self.process_word(word):
                return True, i + 1
        return False, len(sequence)


def zundoko_kiyoshi(max_steps: Optional[int] = None) -> List[str]:
    """
    Run the Zundoko Kiyoshi pattern game.
    
    Args:
        max_steps: Maximum steps before giving up (None for unlimited)
        
    Returns:
        List of generated words until pattern completion
    """
    state_machine = ZundokoStateMachine()
    generated_words = []
    
    step = 0
    while max_steps is None or step < max_steps:
        word = random.choice(["ズン", "ドコ"])
        generated_words.append(word)
        print(word)
        
        if state_machine.process_word(word):
            print("キ・ヨ・シ！")
            break
        
        step += 1
    
    return generated_words


if __name__ == "__main__":
    # Simple demo
    zundoko_kiyoshi()