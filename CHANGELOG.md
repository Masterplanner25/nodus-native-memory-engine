# Changelog

Format: [Keep a Changelog](https://keepachangelog.com)
Versioning: [Semantic Versioning](https://semver.org)

## [Unreleased]

---

## [0.2.0] — 2026-12-06

**The first release that installs beyond Windows/CPython 3.11, and a minor** because
two fixes change what callers get (#8: `traverse_chain(max_depth=0)` returns `[]`;
#9: invalid input raises `TypeError`/`ValueError` on both paths, never
`OverflowError`). It also moves to PyO3 0.29.3, clearing three published advisories
(#11), and is the first release built entirely in CI.

### Added

- **Wheels for Linux, macOS and Windows, on every Python 3.11+** (#1). 0.1.0 and
  0.1.1 published one `cp311-win_amd64` wheel and no sdist, so they installed
  nowhere else. The extension now builds with PyO3's `abi3-py311`, so one wheel per
  platform serves every CPython >= 3.11, and `.github/workflows/wheels.yml` builds
  them: Linux x86_64 and aarch64 (manylinux2014), macOS x86_64 and arm64, Windows
  x64, plus an sdist. Each wheel is tested on its platform under 3.11 and 3.13.
- **`py.typed`, and a type stub for the compiled extension** (`_core.pyi`). mypy is
  clean on the package; CI runs it and checks the wheel ships both files. The
  package's `__init__` imports `_core` relatively, which mypy needs to resolve it.

### Changed

- **The version is written once, in `Cargo.toml`** (#7). The compiled extension
  reported `_core.__version__ == "0.1.0"` while the package was 0.1.1: the version
  sat in five places as two numbers, and a test pinned the stale one. Now
  `pyproject.toml` takes it from `Cargo.toml` (`dynamic`), `src/lib.rs` from
  `CARGO_PKG_VERSION`, and `__version__` from the installed metadata; the tests
  compare with the metadata and refuse a version literal in any of those files.
- Packaging metadata: an SPDX `license = "MIT"` expression with `license-files`,
  keywords, `Typing :: Typed`, and an Issues link on PyPI.

### Fixed

- **`traverse_chain(..., max_depth=0)` returns `[]`** (#8). Decision D8 says it returns
  at most `max_depth` nodes, the start node included, but both the Rust path and the
  Python fallback pushed the start node before checking, so depth 0 returned one
  node. **Not additive:** a caller passing 0 now gets an empty chain. Negative depths
  are part of #9.
- **The Rust and Python paths raise the same exception for invalid input** (#9).
  The Rust signatures take unsigned integers, so a negative count, depth or `top_k`
  raised `OverflowError` natively, while the fallback raised `ValueError` ("math
  domain error"), returned a value (negative `success_count`/`failure_count`), or
  returned `[start]` / `[]` (negative `max_depth` / `top_k`); a float count was
  `TypeError` natively and accepted by the fallback. Now, on both paths, a non-int
  count is `TypeError` and a negative one is `ValueError`, naming the argument where
  it is a scalar. **Not additive:** code catching `OverflowError` sees `ValueError`,
  and the fallback now refuses inputs it used to compute with.

### Security

- **Built against PyO3 0.29.3** (#11). 0.22.6, which every release so far used, is
  affected by GHSA-36hh-v3qg-5jq4 (high: out-of-bounds read in `PyList`/`PyTuple`
  iterators' `nth`), GHSA-chgr-c6px-7xpp (medium) and GHSA-pph8-gcv7-4qj5 (low). The
  extension calls none of those APIs directly, but PyO3's own code converts every
  argument, so the dependency is upgraded rather than argued about.

## [0.1.1] — 2026-08-17

### Changed

- **Floated the `nodus-lang` dependency in the `nodus` extra to `>=4.0.0`**
  (was `>=4.0.0,<5.0.0`). The upper bound made `pip install
  nodus-native-memory-engine[nodus]` unresolvable alongside nodus-lang 5.0.0,
  while nothing in the code was incompatible — the full suite (76 tests) passes
  against 5.0.0 unchanged. The core package has no nodus-lang dependency and was
  never affected.

  The cap was prophylactic rather than earned; no 5.x break was ever recorded
  here. This package's own suite is the check that catches a real break; a cap
  earns its place once a break is known.

## [0.1.0] — 2026-06-10


### Added

**Rust extension (PyO3 / Maturin)**

- `cosine_similarity(a, b)` — single-pair cosine similarity with zero-vector safety
- `batch_cosine_similarity(query, matrix)` — one query vs N embeddings in one Rust call
- `compute_weight(impact, usage, success, failure)` — memory node ranking weight
- `batch_compute_weights(nodes)` — batch weight computation
- `argsort_by_weight(nodes)` — indices sorted by weight descending
- `traverse_chain(id_to_parent, start, max_depth)` — causal chain walk + cycle detection
- `would_create_cycle(id_to_parent, child, parent)` — O(n) cycle pre-check
- `rank_by_similarity(query, embeddings, threshold, top_k)` — top-k by cosine similarity
- `rank_blended(nodes, query, sim_weight, top_k)` — combined weight + similarity pipeline

**Python layer**

- Pure-Python fallback for every function — library works without the compiled extension
- `is_native()` — detect whether Rust extension is loaded
- All functions route to Rust or Python transparently

**nodus-memory integration**

- `nodus_memory.embedding.cosine_similarity()` auto-uses native when available
- `nodus_memory.scoring.ScoreTracker.compute_weight()` auto-uses native when available
- `nodus_memory.scoring.ScoreTracker.batch_weights()` added (native batch path)
- Integration is transparent: nodus-memory tests pass unchanged

  This integration was in a nodus-memory tree that was never published (commit
  `27f95e2` there). The published nodus-memory 0.1.0 does not import this package,
  and no other first-party package does.

**Quality**

- 76 tests; native and fallback results verified to match within 1e-10
- 8 design decisions locked (00-decisions.md)
- 2 design docs: 00-decisions, 01-operations
- BYTECODE_VERSION unchanged (4)

### Design Decisions

- **D1** — No new Nodus opcodes; BYTECODE_VERSION stays 4
- **D2** — Python fallback is first-class; library works without Rust
- **D3** — Rust extension is internal (`_core`); public API is Python
- **D4** — f64 throughout Rust (matches Python float precision)
- **D5** — Maturin mixed mode (Python package + compiled `_core` extension)
- **D6** — No numpy/BLAS; pure Rust stdlib math only
- **D7** — Native results must match Python within 1e-10
- **D8** — max_depth = max number of nodes (not steps)

[0.2.0]: https://github.com/Masterplanner25/nodus-native-memory-engine/releases/tag/v0.2.0
[0.1.1]: https://github.com/Masterplanner25/nodus-native-memory-engine/releases/tag/v0.1.1
[0.1.0]: https://pypi.org/project/nodus-native-memory-engine/0.1.0/
