# Repository provenance and license scope

The initial package layout, module, tests, documentation, metadata, and release
checks were independently authored for this repository from the PySparky
architecture and AI migration requirements. No source code, tests, examples, or
documentation were copied or adapted from the legacy core implementation.

The legacy `pysparky-pyspark-helper` repository retains its existing
CC0-1.0 license and history. Its implementation is not included here and is
not a dependency of this package. No prior CC0 grant is changed or restricted.

Original code and documentation in this repository are licensed under MIT.
The `mise.toml` and `pyproject.toml` structure follows the MIT-licensed
maintainer templates in `PySparky/.github`; no runtime code is copied from that
repository. The package currently has no model adapter implementation.

The workflow calls `PySparky/.github/.github/workflows/python-package.yml` at
immutable commit `b4ae890bded57793705ad7f1e514a6e8741912f3`. Referenced GitHub
Actions execute externally and are not vendored into this repository.

Re-audit provenance before incorporating external implementation, tests,
fixtures, examples, documentation, model assets, or other media. Record exact
sources, license terms, retained notices, and affected files here and in
`THIRD-PARTY-NOTICES.md`.
