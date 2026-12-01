# PySparky AI

MIT-licensed, independently installable AI adapters for native PySpark
workflows. This package is the clean-room destination for PySparky's model
inference adapter; the legacy core repository and its existing CC0-1.0 license
remain unchanged. See [Provenance](PROVENANCE.md) and
[third-party notices](THIRD-PARTY-NOTICES.md).

## Status

The package scaffold is in place, but no inference adapter has been released.
The first planned adapter targets Hugging Face text generation. It will not
load models or download files during package import.

## Optional dependencies

The base package has no mandatory runtime dependencies. Install the `spark`
extra for the tested local Spark version, or the `huggingface` extra when using
the model backend. The Hugging Face and Torch dependencies are not imported by
the base package.

## Development

The maintainer toolchain uses mise for pinned Python, Java, and uv versions and
native uv for the lockfile, environment, tests, and builds:

```sh
mise install python@3.11.18 java@temurin-17.0.21.1+2 uv@0.13.10
uv sync --locked --group spark
uv run --no-sync pytest
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy src
uv build
uv run --no-sync python scripts/check_license_consistency.py --dist dist
```

The tested CI tuples are Python 3.10.22 and 3.11.18 with Temurin 17 and
PySpark 3.5.8. See [issue #1](https://github.com/PySparky/pysparky-ai/issues/1)
for package setup.

## License

Original content in this repository is available under the
[MIT License](LICENSE). Third-party dependencies and separately identified
materials retain their own license terms.
