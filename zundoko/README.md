# Zundoko Package - Beautiful Modular Design

This package demonstrates a clean, extensible architecture using the decorator pattern.

## Architecture

```
zundoko/
├── __init__.py           # Package exports
├── core.py              # Single source of truth for state machine logic
├── decorators/          # Enhancement decorators
│   ├── formal.py       # Formal verification capabilities
│   ├── concurrent.py   # Thread safety
│   └── fault_tolerant.py # Error recovery
└── ultimate.py         # Example of composed features
```

## Design Principles

1. **Single Responsibility**: Core logic in one place (`core.py`)
2. **Open/Closed**: Extend via decorators without modifying core
3. **DRY**: No duplication of state machine logic
4. **Composable**: Mix and match features as needed

## Usage Examples

### Basic Usage
```python
from zundoko import ZundokoStateMachine

machine = ZundokoStateMachine()
machine.process_word("ズン")  # Returns False
machine.process_word("ドコ")  # Returns False (resets)
```

### With Formal Verification
```python
from zundoko import ZundokoStateMachine, with_formal_verification

@with_formal_verification
class VerifiedMachine(ZundokoStateMachine):
    pass

machine = VerifiedMachine()
# Now has formal verification capabilities
props = machine.get_formal_properties()
```

### Thread-Safe Version
```python
from zundoko import ZundokoStateMachine, thread_safe

@thread_safe
class SafeMachine(ZundokoStateMachine):
    pass

# Can be safely used from multiple threads
```

### Combining Features
```python
from zundoko import ZundokoStateMachine
from zundoko.decorators import with_formal_verification, thread_safe, fault_tolerant

@fault_tolerant
@thread_safe
@with_formal_verification
class UltimateMachine(ZundokoStateMachine):
    """All features combined!"""
    pass
```

### Pre-configured Ultimate Version
```python
from zundoko.ultimate import UltimateZundoko

machine = UltimateZundoko()
# Has all features pre-configured
```

## Why This Design is Beautiful

1. **Clear Separation**: Each file has one clear purpose
2. **Easy to Understand**: Decorators clearly show what features are added
3. **Flexible**: Use only what you need
4. **Testable**: Each component can be tested in isolation
5. **Maintainable**: Changes to one feature don't affect others
6. **Pythonic**: Uses standard Python patterns (decorators)

## Feature Decorators

### `@with_formal_verification`
- Adds mathematical proofs of correctness
- Tracks transition history
- Verifies state invariants

### `@thread_safe`
- Adds thread-safe locking
- Tracks concurrent access
- Provides atomic operations

### `@fault_tolerant`
- Adds checkpointing and recovery
- Enables fault injection for testing
- Implements retry logic

## Key Benefits

- **No Duplication**: Single implementation enhanced by decorators
- **Clean API**: Intuitive and discoverable
- **Extensible**: Easy to add new decorators
- **Professional**: Production-ready design pattern