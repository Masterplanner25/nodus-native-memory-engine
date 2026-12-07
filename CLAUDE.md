# nodus-native-memory-engine — Claude instructions

## What this is, and where it sits

A PyO3/Maturin Rust extension for memory hot paths: cosine similarity (single and
batch), node weights, argsort, causal-chain traversal and cycle checks, and ranking
(`rank_by_similarity`, `rank_blended`). Every operation has a **pure-Python
fallback** in `nodus_native_memory_engine/__init__.py`; `is_native()` says which path
is active. The Rust lives in `src/lib.rs` and builds to
`nodus_native_memory_engine/_core.cp311-win_amd64.pyd`. Published to **PyPI** as
`nodus-native-memory-engine`.

How it relates to Nodus (the language lives at `C:\dev\Coding Language`, repo
`Masterplanner25/Nodus`):

- No runtime dependency on `nodus-lang`; the `nodus` extra declares
  `nodus-lang>=4.0.0`, uncapped.
- It is a **registered dependent** (`tools/nodus_lang_dependents.json` in the
  language repo): nodus-lang's Gate 10a runs this suite, because
  `tests/test_invariants.py` imports `nodus.vm.vm` for its no-new-opcodes check.
- **No first-party code imports it today** (checked 2026-12-05: nodus-lang,
  nodus-memory, nodus-sdk, nodus-mcp, nodus-mcp-server, Infinity Claw). Its CHANGELOG 0.1.0 and `docs/design/01-operations.md`
  § E describe nodus-memory auto-using it; that integration was in an older,
  unpublished nodus-memory tree, and both now say so.
- Notes in the language repo: `docs/ecosystem/COMPANION_REPOS.md`
  § nodus-native-memory-engine, and `docs/AGENT_EXPERIENCE.md` EXP-003 and EXP-015.

## Running and testing

```powershell
cd C:\dev\nodus-native-memory-engine
PYTHONPATH="C:/dev/Coding Language/src" "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m ruff check .
```

The language repo's `.venv` has this package installed editable, so the suite runs
against the `.pyd` already in the checkout. Run the whole suite, ruff and `cargo fmt
--check` before pushing.

**CI** (`.github/workflows/ci.yml`, since 2026-12-06) runs one job, `test`, on Linux, on
every push and PR. It installs the stable Rust toolchain, runs `cargo fmt --check` and `cargo clippy
--release --all-targets -D warnings`,
builds the extension through an editable install of `.[nodus]` on Python 3.11 (the
floor), runs ruff (pinned in CI; its rules are stated in `pyproject.toml`) and pytest
on the native path, and repeats the build and pytest on 3.12 and 3.13. It then checks
every public function on the pure-Python fallback with `_core` hidden, builds a wheel
and sdist with maturin, runs `twine check`, and installs the wheel outside the
checkout, where `is_native()` must be true. Clippy became a gate after the PyO3 0.29
upgrade (#11) removed four of its five findings; it cannot run on this machine
(Application Control blocks cargo's build scripts), so CI is where it runs. `test` is
the required status check on `main`, and
the branch must be up to date with `main`. The protection applies to admins too.
Renaming the job means changing the protection rule in the same change.

**The suite requires the native extension.** `TestNativeExtensionLoaded` in
`tests/test_invariants.py` asserts `is_native()` and fails without it. The rest of the
suite passes on the fallback.

To rebuild the extension after changing `src/lib.rs` (Rust, cargo and maturin are
installed; maturin is in the `.venv`):

```powershell
$env:VIRTUAL_ENV = "C:/dev/Coding Language/.venv"; & "C:/dev/Coding Language/.venv/Scripts/maturin.exe" develop --release
```

## Windows Application Control (this machine)

**A new or rebuilt `.pyd` can be blocked**, and so can an unchanged one:

```
ImportError: DLL load failed while importing _core: An Application Control policy has blocked this file.
```

At the nodus-lang 6.0.2 cut (2026-11-29) the June `.pyd` that had loaded the day
before was refused, and Gate 10a failed exactly the three `TestNativeExtensionLoaded`
tests (EXP-015). To tell a machine problem from a code problem, import the extension
without nodus-lang on the path:

```powershell
cd C:\dev\nodus-native-memory-engine
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -I -c "import nodus_native_memory_engine._core"
```

If that fails the same way, the cause is the policy. Report it; do not skip or weaken
the native tests to get a green run. Before running `maturin develop`, expect that the
rebuilt file may not load.

## Rules

- **Every operation needs both implementations**, Rust in `src/lib.rs` and Python in
  `__init__.py`, and the tests check they agree (within 1e-10).
- **Both paths agree on invalid input too** (#9): a non-int count, depth or `top_k`
  is `TypeError`, a negative one `ValueError`, on either path. Scalars are checked
  in the public wrappers before routing (`_require_count`); the Python fallback
  checks each node's counts in `_py_compute_weight`; a native `OverflowError` from a
  batch is re-raised as `ValueError`. Do not add a per-element check to a native
  batch path: it would cost the speed the extension exists for. A new operation
  joins `_INVALID` in `tests/test_invariants.py`, which runs each case on both paths.
- **The no-new-opcodes test asserts this package leaves nodus-lang's opcode set
  alone**, not nodus-lang's `BYTECODE_VERSION`. It used to pin `== 4`, which this
  package cannot change, and nodus-lang 5.17.0 turned it red (PR #4).
- **Release wheels come from `.github/workflows/wheels.yml`, never from this machine**
  (#1). PyO3's `abi3-py311` feature makes one wheel per platform serve every CPython
  >= 3.11: Linux x86_64 and aarch64 (manylinux2014), macOS x86_64 and arm64, Windows
  x64, plus the sdist. The workflow tests each wheel on its platform under 3.11 and
  3.13 (the macOS x86_64 one is cross-built and only `twine check`ed) and checks all
  six files are present. 0.1.0 and 0.1.1 shipped a `cp311-win_amd64` wheel only, so
  they install nowhere else. Runner labels go stale: `macos-14` stopped being
  supported, and the workflow uses `macos-latest`.

## Version: one place, `Cargo.toml`

Since #7 the version is written once, in `Cargo.toml` (`version =`). `pyproject.toml`
declares `dynamic = ["version"]`, so maturin takes it from there; `src/lib.rs` reports
it with `env!("CARGO_PKG_VERSION")`; `__init__.__version__` reads the installed
metadata. `tests/test_invariants.py` checks `_core.__version__` and `__version__`
against the metadata, and fails if any of the three files writes a version literal.

Until 0.1.1 they were two numbers in five places, and the core said 0.1.0 while the
package was 0.1.1. **A local `.pyd` keeps the version it was built with**, so after a
bump `test_core_version` fails locally until the extension is rebuilt; CI rebuilds.

## Release

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] - date`; bump `version` in `Cargo.toml`
   (and `Cargo.lock`, which cargo updates on the next build).
2. Run the suite with the native extension loaded. PR to `main` and merge it.
3. Tag the merge commit `vX.Y.Z` and push the tag. That runs the Wheels workflow;
   wait until every job is green.
4. Download its six files into an empty directory:
   `gh run download <run-id> --dir dist` (the artifacts land in per-platform
   folders; move the `.whl` and `.tar.gz` files up into `dist/`). Do not build
   locally: a wheel from this machine covers one platform only.
5. `python -m twine check dist/*`, then `python -m twine upload dist/*` (account-scoped
   token in `~/.pypirc`). **Never write a token into any file in any repo.** Create
   the GitHub release from the tag, with the same files, **only after** the upload
   succeeds.
6. `pip install nodus-native-memory-engine==X.Y.Z` in a fresh venv to confirm. A fresh
   venv on this machine may have its native DLLs blocked (EXP-003): check
   `is_native()` before trusting the result. PyPI's JSON API and simple index lag for
   minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`**; it requires a PR. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge,
  even after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `target/`, `*.pyd` and `*.pdb` are gitignored; never commit a build product.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
