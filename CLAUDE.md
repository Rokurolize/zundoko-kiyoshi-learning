# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an educational Python project implementing a state machine for "Zundoko Kiyoshi" pattern recognition (detecting "ズンズンズンズンドコ" sequences). The project demonstrates comprehensive software quality practices including extensive testing, static analysis, and formal verification concepts.

## Development Environment Setup

**Always work within the virtual environment:**

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

## Essential Commands

### Testing Commands
```bash
# Run all tests (83 test functions, 1,976+ individual test cases)
python -m pytest -v

# Run specific test file
python -m pytest tests/test_state_machine.py -v

# Run tests with coverage
python -m coverage run -m pytest
python -m coverage report

# Run single test function
python -m pytest tests/test_state_machine.py::TestZundokoStateMachine::test_initial_state -v
```

### Code Quality Commands
```bash
# Static analysis (expect 10.00/10 score)
pylint zundoko.py

# Code style checking (expect 0 violations)
flake8 zundoko.py

# Run main program
python zundoko.py
```

### Development Workflow
```bash
# Full quality check sequence
python -m pytest -v
python -m coverage run -m pytest && python -m coverage report
flake8 zundoko.py
pylint zundoko.py
```

## Architecture Overview

### Core Implementation (`zundoko.py`)

**ZundokoStateMachine Class**: The heart of the implementation
- **States**: 5-state finite state machine (0-4)
  - State 0: Initial (no pattern detected)
  - State 1-3: Progressive "ズン" detection  
  - State 4: Ready for completion with "ドコ"
- **Key Methods**:
  - `process_word(word)`: Core state transition logic
  - `process_sequence(sequence)`: Batch processing
  - `reset()`: Return to initial state
  - `get_state()`, `get_step_count()`: State inspection

**zundoko_kiyoshi Function**: Entry point for pattern generation and detection with optional step limits for testing.

### Test Architecture (`tests/`)

The test suite follows a multi-layered strategy:

1. **`test_state_machine.py`**: Core unit tests for state machine logic
2. **`test_property_based.py`**: Property-based tests using Hypothesis (generates 1,900+ test cases automatically)
3. **`test_boundary_edge_cases.py`**: Boundary value analysis and edge case testing
4. **`test_stress.py`**: Performance and reliability stress testing
5. **`test_coverage_completeness.py`**: Ensures 100% code coverage
6. **`test_main_*.py`**: Tests for main execution paths

### Key Design Principles

- **Deterministic Behavior**: Same input always produces same output
- **Complete State Coverage**: All state transitions explicitly defined
- **Input Validation**: Strict validation with ValueError for invalid inputs
- **Type Safety**: Full type hints with runtime validation
- **Mathematical Properties**: Formal invariants maintained and tested

## Testing Strategy

### Test Categories and Purpose
- **Unit Tests**: Verify individual component behavior
- **Property-Based Tests**: Mathematical invariant verification using Hypothesis
- **Boundary Tests**: Edge cases and limits (Unicode, performance, memory)
- **Stress Tests**: Long-duration and high-volume operations
- **Integration Tests**: End-to-end workflow verification

### Expected Test Results
- **83 passed tests, 5 warnings** (warnings are expected - pytest marker configuration)
- **100% code coverage** for `zundoko.py` (48/48 lines)
- **All property-based tests pass** (1,900+ generated test cases)

## Quality Standards

### Code Quality Expectations
- **Pylint Score**: 10.00/10 (perfect score)
- **Flake8**: Zero violations
- **Coverage**: 100% line coverage
- **Type Safety**: Full type annotation coverage

### State Machine Correctness
- **Completeness**: All (state, input) combinations defined
- **Determinism**: Unique output for each (state, input) pair
- **Safety**: Invalid inputs properly rejected
- **Liveness**: Target pattern always eventually detected

## Troubleshooting

### Common Issues
1. **Import Errors**: Ensure virtual environment is activated
2. **Test Failures**: Check Python version (requires 3.12+)
3. **Coverage Issues**: Ensure coverage runs in same environment as tests

### Environment Reset
```bash
# Clean slate if environment issues occur
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Key Files for Understanding

- **`zundoko.py`**: Core implementation - study the state machine logic
- **`tests/test_state_machine.py`**: Basic behavior verification
- **`tests/test_property_based.py`**: Mathematical property verification
- **`FORMAL_VERIFICATION.md`**: Mathematical model and proofs
- **`TEST_SUMMARY.md`**: Comprehensive test results overview

This codebase demonstrates production-quality software engineering practices applied to a simple algorithmic problem for educational purposes.