"""Type stub for the compiled Rust extension (``src/lib.rs``).

Every function is positional-only from Python's side and has no defaults; the
wrappers in ``__init__.py`` add defaults and the pure-Python fallback. Sequence
arguments are extracted by PyO3 from any sequence that is not a ``str``; the
``id_to_parent`` mapping must be a ``dict``. Keep this in step with ``src/lib.rs``.
"""
from collections.abc import Sequence
from typing import Optional

__version__: str

def cosine_similarity(a: Sequence[float], b: Sequence[float], /) -> float: ...
def batch_cosine_similarity(
    query: Sequence[float], matrix: Sequence[Sequence[float]], /
) -> list[float]: ...
def compute_weight(
    impact_score: float, usage_count: int, success_count: int, failure_count: int, /
) -> float: ...
def batch_compute_weights(nodes: Sequence[tuple[float, int, int, int]], /) -> list[float]: ...
def argsort_by_weight(nodes: Sequence[tuple[float, int, int, int]], /) -> list[int]: ...
def traverse_chain(
    id_to_parent: dict[str, Optional[str]], start_id: str, max_depth: int, /
) -> list[str]: ...
def would_create_cycle(
    id_to_parent: dict[str, Optional[str]], child_id: str, parent_id: str, /
) -> bool: ...
def rank_by_similarity(
    query: Sequence[float],
    embeddings: Sequence[tuple[str, Sequence[float]]],
    threshold: float,
    top_k: int,
    /,
) -> list[str]: ...
def rank_blended(
    nodes: Sequence[tuple[str, float, int, int, int, Optional[Sequence[float]]]],
    query: Sequence[float],
    sim_weight: float,
    top_k: int,
    /,
) -> list[str]: ...
