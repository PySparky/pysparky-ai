# Migration from the legacy AI helper

The legacy core exposes
`pysparky.functions.ai.llm.build_text_generation_udf`. Its clean-room
replacement is
`pysparky_ai.huggingface.build_text_generation_udf` in this repository.

```python
# Legacy import
from pysparky.functions.ai.llm import build_text_generation_udf

# Replacement import
from pysparky_ai.huggingface import build_text_generation_udf
```

The replacement keeps the function name and arguments: model broadcast,
tokenizer broadcast, and system prompt. The runtime needs PySpark and the
`huggingface` extra (`transformers` and `torch`). The base package imports
neither Spark nor the model libraries. Load the model and tokenizer explicitly,
review the model revision, and broadcast the prepared objects as described in
the [adapter guide](huggingface.md).

There are two intentional behavior changes. The replacement returns `None`
when its input is null, without reading either broadcast; the legacy callable
formatted that input into the prompt. The replacement reads `Broadcast.value`
inside the worker callable, while the legacy implementation read both values
when building the UDF on the driver. The new behavior is covered by synthetic
local Spark tests and does not require model downloads.

The legacy repository remains under its existing CC0-1.0 grant. This package
and this migration guide are original MIT-licensed work based on the approved
migration specification. No legacy code, tests, notebook cells, or examples
were copied or adapted, and no prior CC0 grant is changed or restricted. See
[PROVENANCE.md](../PROVENANCE.md) for the licensing decision and source history.

No PyPI release has been verified. Do not treat a source checkout or a GitHub
repository as a published package release.
