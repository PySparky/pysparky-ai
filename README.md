# PySparky AI

MIT-licensed, independently installable AI adapters for native PySpark
workflows. The package is being developed as a clean-room replacement for the
AI helper in `pysparky-pyspark-helper`; the legacy repository and its existing
license remain unchanged.

The design keeps Spark and model backends optional. Importing the base package
will not load PySpark, Transformers, or Torch, download models, or create a
Spark session. Runtime adapters and their exact action, worker, and dependency
behavior will be documented and tested before release.

The public API is not available yet. Package setup and engineering standards
are tracked in [issue #1](https://github.com/PySparky/pysparky-ai/issues/1).
