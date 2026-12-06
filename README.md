# nodus-native-memory-engine

> **Status:** v0.1.1 — published on [PyPI](https://pypi.org/project/nodus-native-memory-engine/).
> Only a `cp311-win_amd64` wheel has been published (for both 0.1.0 and 0.1.1), and
> there is no sdist, so `pip install` works on **Windows x64 with CPython 3.11 only**.
> On any other platform or Python version, build from source (see below).

Rust-accelerated memory scoring, similarity, and traversal for Nodus agents.

Provides native implementations of memory hot-path operations: cosine similarity,
weight scoring, causal chain traversal, and combined ranking.

## Installation

```
pip install nodus-native-memory-engine
```

No other package imports this one automatically. In particular, the published
`nodus-memory` does not use it: call its functions directly.

## Operations

| Function | Description |
|----------|-------------|
| `cosine_similarity(a, b)` | Single-pair cosine similarity |
| `batch_cosine_similarity(query, matrix)` | One query vs many embeddings |
| `compute_weight(impact, usage, success, fail)` | Memory node ranking weight: `impact * (1 + success_ratio) * log1p(usage)` |
| `batch_compute_weights(nodes)` | Batch weight computation over `(impact, usage, success, failure)` tuples |
| `argsort_by_weight(nodes)` | Sort indices by weight descending |
| `traverse_chain(id_to_parent, start_id, max_depth=10)` | Causal chain walk + cycle detection |
| `would_create_cycle(id_to_parent, child_id, parent_id)` | Cycle pre-check |
| `rank_by_similarity(query, embeddings, threshold=0.7, top_k=5)` | Top-k node IDs by cosine similarity |
| `rank_blended(nodes, query, sim_weight=0.5, top_k=10)` | Combined weight + similarity ranking |
| `is_native()` | True if Rust extension is loaded |

```python
from nodus_native_memory_engine import cosine_similarity, rank_by_similarity, traverse_chain

print(cosine_similarity([1.0, 0.0], [1.0, 1.0]))
print(rank_by_similarity([1.0, 0.0], [("a", [1.0, 0.1]), ("b", [0.0, 1.0])], threshold=0.5))
print(traverse_chain({"c": "b", "b": "a", "a": None}, "c"))
```

Output:

```
0.7071067811865475
['a']
['a', 'b', 'c']
```

## Pure Python fallback

Every function also has a pure-Python implementation in
`nodus_native_memory_engine/__init__.py`, used when the compiled `_core`
extension cannot be imported. Use `is_native()` to check which path is active:

```python
from nodus_native_memory_engine import is_native
print(is_native())   # True = Rust extension, False = pure Python
```

The fallback has the same API but is slower on large batches. It is in the
source, not in a separate wheel: the published wheels all contain the compiled
extension, and building from source (below) compiles it too.

## Build requirements (Rust extension)

- Rust 1.93.1+
- maturin 1.12.6+
- Python 3.11+

```bash
# Build and install into the active virtualenv
maturin develop --release

# Or build a wheel for this machine's platform and Python
maturin build --release --out dist
```

`pip install .` from a checkout also works: maturin is the build backend, so it
needs the same Rust toolchain.

## Development

```bash
maturin develop --release
pip install pytest "nodus-lang>=4.0.0"
pytest tests/ -q
```

The suite needs the compiled extension: the three tests in
`TestNativeExtensionLoaded` fail when `is_native()` is False. `nodus-lang` is
needed for the no-new-opcodes test, which is skipped without it.

## License

MIT — see [LICENSE](LICENSE).
