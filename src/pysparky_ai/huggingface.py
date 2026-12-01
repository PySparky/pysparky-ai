"""Spark UDF adapters for preloaded Hugging Face compatible objects."""

from __future__ import annotations

from importlib import import_module
from typing import Any


def _pyspark_api() -> tuple[Any, Any, Any]:
    try:
        pyspark = import_module("pyspark")
        functions = import_module("pyspark.sql.functions")
        types = import_module("pyspark.sql.types")
    except ModuleNotFoundError as error:
        if error.name not in {"pyspark", "py4j"}:
            raise
        raise ImportError(
            "The text-generation adapter requires PySpark. Install the Spark extra "
            "with `pip install 'pysparky-ai[spark]'`; install the Hugging Face extra "
            "as well to load Transformers models."
        ) from error

    return pyspark.Broadcast, functions.udf, types.StringType


def build_text_generation_udf(
    model_bc: Any,
    tokenizer_bc: Any,
    system_prompt: str,
) -> Any:
    """Create a Spark UDF that generates text with broadcast model objects.

    ``model_bc`` and ``tokenizer_bc`` must be Spark broadcasts containing
    already-loaded model and tokenizer objects. Broadcast values are accessed
    inside the worker callable, not resolved while this factory runs on the
    driver. Models are neither loaded nor downloaded by this package.

    Each non-null input is passed to the tokenizer as
    ``f"{system_prompt}: {user_input}"`` with ``return_tensors="pt"``. The
    first generated sequence is decoded with special tokens skipped. A null
    input returns null without accessing either broadcast; an empty string is
    sent to the model with the prompt separator.

    The caller is responsible for loading a CPU-ready model and tokenizer and
    broadcasting them. This adapter does not select a device, manage worker
    lifecycle, or catch model errors.

    Raises:
        ImportError: If PySpark is not installed.
        TypeError: If either broadcast argument is not a Spark Broadcast or
            ``system_prompt`` is not a string.
    """
    broadcast_type, udf, string_type = _pyspark_api()

    if not isinstance(model_bc, broadcast_type):
        raise TypeError("model_bc must be a pyspark.Broadcast instance")
    if not isinstance(tokenizer_bc, broadcast_type):
        raise TypeError("tokenizer_bc must be a pyspark.Broadcast instance")
    if not isinstance(system_prompt, str):
        raise TypeError("system_prompt must be a string")

    def generate_text(user_input: str | None) -> str | None:
        if user_input is None:
            return None

        full_input = f"{system_prompt}: {user_input}"
        model = model_bc.value
        tokenizer = tokenizer_bc.value
        inputs = tokenizer(full_input, return_tensors="pt")
        outputs = model.generate(**inputs)
        return tokenizer.decode(outputs[0], skip_special_tokens=True)

    return udf(generate_text, returnType=string_type())
