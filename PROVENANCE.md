# Repository provenance and license scope

The initial package layout, module, tests, documentation, metadata, and release
checks were independently authored for this repository from the PySparky
architecture and AI migration requirements. No source code, tests, examples, or
documentation were copied or adapted from the legacy core implementation.

The legacy `pysparky-pyspark-helper` repository retains its existing
CC0-1.0 license and history. Its implementation is not included here and is
not a dependency of this package. No prior CC0 grant is changed or restricted.

Before implementing the text-generation adapter, the legacy
`pysparky/functions/ai/llm.py` history was reviewed. Its initial implementation
is commit `bcc87cc7ad90028d170a9af6a478d65ed219cc07` (2025-07-04); the core
repository carried CC0-1.0 at that revision and still does. Git records the
commit author, but that metadata alone does not establish broader copyright
ownership. Conflicting MIT package metadata was not treated as a relicensing
grant or as overriding the CC0-1.0 LICENSE. The new adapter is authored from the
owner-approved migration specification and the documented prompt/output
behavior; no legacy source, tests, notebook cells, or examples are copied or
adapted.

Original code and documentation in this repository are licensed under MIT.
The `mise.toml` and `pyproject.toml` structure follows the MIT-licensed
maintainer templates in `PySparky/.github`; no runtime code is copied from that
repository. The adapter is implemented in `src/pysparky_ai/huggingface.py`; the
migration guide records its public import mapping and intentional behavior
differences without copying the legacy implementation or tests. No PyPI release
has been verified.

The package-validation and release-validation workflows call
`PySparky/.github/.github/workflows/python-package.yml` at immutable commit
`b4ae890bded57793705ad7f1e514a6e8741912f3`. Referenced GitHub Actions execute
externally and are not vendored into this repository.

Re-audit provenance before incorporating external implementation, tests,
fixtures, examples, documentation, model assets, or other media. Record exact
sources, license terms, retained notices, and affected files here and in
`THIRD-PARTY-NOTICES.md`.

The repository-level `AGENTS.md` was written from PySparky issue #11 and the
owner's one-board decision. It is original project guidance; no third-party
policy text or implementation code was copied, and no license scope changed.
