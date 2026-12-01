# Hugging Face text generation

`pysparky_ai.huggingface.build_text_generation_udf` creates a regular Spark
Python UDF around a preloaded model and tokenizer. The package does not load a
model, download files, or create a Spark session.

Install the optional dependencies in the environment that runs the driver and
Python workers:

```sh
pip install 'pysparky-ai[spark,huggingface]'
```

Load and review the model explicitly, then broadcast both objects:

```python
from pyspark.sql import SparkSession
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from pysparky_ai.huggingface import build_text_generation_udf

spark = SparkSession.builder.getOrCreate()
model_id = "google/flan-t5-small"
model_revision = "<reviewed-model-revision>"

tokenizer = AutoTokenizer.from_pretrained(model_id, revision=model_revision)
model = AutoModelForSeq2SeqLM.from_pretrained(model_id, revision=model_revision)
model.eval()

generate_text = build_text_generation_udf(
    spark.sparkContext.broadcast(model),
    spark.sparkContext.broadcast(tokenizer),
    "Summarize the following text",
)

result = input_df.withColumn("summary", generate_text("text"))
```

Replace the model ID and revision with artifacts approved for your deployment.
Use a fixed tag or commit hash for reproducible model loading instead of a
mutable revision. Do not enable remote model code unless it has been reviewed
for your environment. `build_text_generation_udf` accepts already-loaded
broadcast objects and accesses their `.value` properties from its worker
callable, so resolving the model and tokenizer is not done by the UDF factory
on the driver.

## Input and output behavior

The UDF declares a Spark `StringType` result. A non-null input is combined as
`"<system prompt>: <input>"`, tokenized with `return_tensors="pt"`, passed to
`model.generate`, and decoded from its first sequence with special tokens
skipped. A null input returns null without reading either broadcast. An empty
string is passed to the model with the prompt separator. Tokenizer, model, and
decode errors propagate from the worker and can cause Spark task retries.

## Execution limits

The initial adapter supports CPU-ready model objects. Prepare the model on the
driver and call `model.eval()` before broadcasting it. It does not move tensors
or models to a device, batch rows, add retry logic, or manage worker shutdown.
Configure Spark's task retry behavior for your deployment; a failed task may
run again, so inference code must not rely on exactly-once execution or
external side effects.

Broadcasting transfers model data to executors, but each Python worker may
materialize its own model object and consume substantial memory. In Spark
3.5.8, `spark.python.worker.reuse` defaults to `true`; with reuse enabled, a
fixed set of Python workers can serve multiple tasks. `Broadcast.value` lazily
loads and caches its value on the worker-side broadcast object, so a reused
worker can retain the model between tasks while that broadcast remains
registered. A worker restart, disabled reuse, or executor replacement may
materialize the model again. This does not guarantee one model copy per
executor; concurrent Python workers can each hold a copy.

The adapter does not create a second model cache or manage broadcast cleanup.
The caller owns the broadcasts and must keep them valid while Spark actions use
the UDF. After the last use, the caller may call `unpersist()` to remove cached
executor copies or `destroy()` to invalidate the broadcast and its metadata.
Validate model size, executor memory, worker count, and task parallelism on
representative infrastructure before using it at scale. The test suite uses
synthetic models and makes no network calls. See the Spark 3.5.8
[configuration reference](https://spark.apache.org/docs/3.5.8/configuration.html)
and [PySpark Broadcast API](https://spark.apache.org/docs/3.5.8/api/python/reference/api/pyspark.Broadcast.html).
