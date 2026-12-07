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

# Test and lint dependencies (there is no `dev` extra)
pip install pytest "nodus-lang>=4.0.0" ruff==0.17.6 mypy==2.1.0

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
- Rust: edition 2021, PyO3 0.29 (0.22 was affected by three published advisories,
  #11). Format with `cargo fmt`; CI runs `cargo fmt --check` and
  `cargo clippy --release --all-targets -- -D warnings`
- Every operation must have both a Rust implementation (`src/lib.rs`) and a
  pure Python fallback (`nodus_native_memory_engine/__init__.py`)
- `is_native()` must always be callable regardless of which path is active
- `nodus_native_memory_engine/_core.pyi` is the type stub for `src/lib.rs`: change
  it with any `#[pyfunction]` signature (the package ships `py.typed`)

## Test structure

| File | Coverage |
|---|---|
| `test_similarity.py` | cosine_similarity, batch_cosine_similarity |
| `test_scoring.py` | compute_weight, batch_compute_weights, argsort_by_weight |
| `test_traversal.py` | traverse_chain, would_create_cycle |
| `test_ranking.py` | rank_by_similarity, rank_blended |
| `test_invariants.py` | API contract assertions; native extension loaded; native and Python results agree; no new nodus-lang opcodes |

## Submitting changes

`main` is protected. Every change goes through a pull request, including the
maintainer's.

1. Fork the repo, or create a branch from `main`.
2. Add matching tests for any new operation, and implement both the Rust and the
   pure-Python path.
3. Add an entry under `## [Unreleased]` in `CHANGELOG.md`, in the same PR.
4. Open a pull request saying what changes and why.
5. CI (`.github/workflows/ci.yml`) runs the `test` job on Linux: `cargo fmt --check`,
   `cargo clippy -D warnings`, a build of the extension, ruff, mypy, pytest on the native path on Python 3.11,
   3.12 and 3.13, the fallback with the extension hidden, and a maturin wheel that
   must load natively. The PR can merge only when `test` passes and the branch is up
   to date with `main`. Use "Update branch" on the PR if it falls behind.
6. A PR that touches `Cargo.toml`, `Cargo.lock`, `src/`, `pyproject.toml` or the wheel
   workflow also runs `.github/workflows/wheels.yml`, which builds the five release
   wheels and the sdist and tests each wheel on its platform. It is not a required
   check, but a red run there means the next release cannot ship.
