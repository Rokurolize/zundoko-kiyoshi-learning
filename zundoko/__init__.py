"""
Zundoko Kiyoshi - Beautiful, extensible implementation.

A clean, modular design demonstrating software engineering excellence.
"""

from .core import ZundokoStateMachine, zundoko_kiyoshi

# Import decorators for easy access
from .decorators import (
    with_formal_verification,
    thread_safe,
    fault_tolerant
)

__all__ = [
    'ZundokoStateMachine',
    'zundoko_kiyoshi',
    'with_formal_verification',
    'thread_safe', 
    'fault_tolerant'
]

__version__ = '2.0.0'