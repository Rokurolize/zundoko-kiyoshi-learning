"""
Thread safety decorator for ZundokoStateMachine.

Adds thread-safe operations and concurrent execution support.
"""

import threading
from typing import Type, Any
from functools import wraps
import time


def thread_safe(cls: Type) -> Type:
    """
    Decorator that makes a state machine thread-safe.
    
    This decorator:
    - Adds locking for all state modifications
    - Provides atomic operations
    - Tracks concurrent access metrics
    """
    
    class ThreadSafe(cls):
        """Enhanced state machine with thread safety."""
        
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._lock = threading.RLock()
            self._access_count = 0
            self._concurrent_threads = set()
            self._max_concurrent = 0
        
        def _track_thread(self):
            """Track concurrent thread access."""
            thread_id = threading.get_ident()
            self._concurrent_threads.add(thread_id)
            self._max_concurrent = max(
                self._max_concurrent, 
                len(self._concurrent_threads)
            )
        
        def _untrack_thread(self):
            """Remove thread from tracking."""
            thread_id = threading.get_ident()
            self._concurrent_threads.discard(thread_id)
        
        def process_word(self, word: str) -> bool:
            """Thread-safe word processing."""
            with self._lock:
                self._track_thread()
                self._access_count += 1
                try:
                    return super().process_word(word)
                finally:
                    self._untrack_thread()
        
        def reset(self):
            """Thread-safe reset."""
            with self._lock:
                super().reset()
        
        def get_state(self) -> int:
            """Thread-safe state access."""
            with self._lock:
                return super().get_state()
        
        def get_step_count(self) -> int:
            """Thread-safe step count access."""
            with self._lock:
                return super().get_step_count()
        
        def process_sequence(self, sequence):
            """Thread-safe sequence processing."""
            with self._lock:
                return super().process_sequence(sequence)
        
        def get_concurrency_stats(self) -> dict:
            """Get thread safety statistics."""
            with self._lock:
                return {
                    'total_accesses': self._access_count,
                    'current_threads': len(self._concurrent_threads),
                    'max_concurrent': self._max_concurrent,
                    'lock_type': 'reentrant'
                }
    
    # Preserve original class metadata
    ThreadSafe.__name__ = f"ThreadSafe{cls.__name__}"
    ThreadSafe.__qualname__ = f"ThreadSafe{cls.__qualname__}"
    if cls.__doc__:
        ThreadSafe.__doc__ = cls.__doc__ + "\n\n[Enhanced with thread safety]"
    
    return ThreadSafe