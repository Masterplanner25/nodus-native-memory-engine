# Contributing to nodus-native-memory-engine

## Setup

This package has both a Rust extension (`src/lib.rs`) and a pure Python
fallback (`nodus_native_memory_engine/__init__.py`). The test suite requires
the compiled extension (see below).

### With Rust extension (full dev)

```bash
git clone https://github.com/Masterplanner25/nodus-native-memory-engine.git
cd nodus-native-memory-engine

# Build Rust extension
maturin develop --release

# Test dependencies (there is no `dev` extra)
pip install pytest "nodus-lang>=4.0.0"

# Run tests
pytest tests/ -q
```

Requires: Rust 1.93.1+, maturin 1.12.6+.

### Without the Rust extension

There is no pure-Python install path: maturin is the build backend, so
`pip install -e .` compiles the extension too. If the extension is present but
cannot be imported, the package falls back to Python and `is_native()` returns
`False`; in that state the three tests in `TestNativeExtensionLoaded`
(`tests/test_invariants.py`) fail and the rest pass. Without `nodus-lang`
installed, `TestNoNewOpcodes` is skipped.

## Code style

- Python 3.11+
- Rust: edition 2021, PyO3 0.22.6
- Every operation must have both a Rust implementation (`src/lib.rs`) and a
  pure Python fallback (`nodus_native_memory_engine/__init__.py`)
- `is_native()` must always be callable regardless of which path is active

## Test structure

| File | Coverage |
|---|---|
| `test_similarity.py` | cosine_similarity, batch_cosine_similarity |
| `test_scoring.py` | compute_weight, batch_compute_weights, argsort_by_weight |
| `test_traversal.py` | traverse_chain, would_create_cycle |
| `test_ranking.py` | rank_by_similarity, rank_blended |
| `test_invariants.py` | API contract assertions; native extension loaded; native and Python results agree; no new nodus-lang opcodes |

## Submitting changes

1. Fork the repo and create a branch from `main`
2. Add matching tests for any new operation
3. Ensure both Rust and pure Python paths are implemented
4. Ensure `pytest tests/ -q` passes
5. Open a pull request with a description of what changes and why
