from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import PropertyMock, patch

import pytest
from spark_fakes import FakeModel, FakeTokenizer

from pysparky_ai.huggingface import build_text_generation_udf


def test_adapter_reports_missing_pyspark(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "pyspark", None)

    with pytest.raises(ImportError, match="requires PySpark"):
        build_text_generation_udf(None, None, "prompt")


def test_spark_udf_composes_prompt_decodes_and_passes_null(spark) -> None:
    model_bc = spark.sparkContext.broadcast(FakeModel())
    tokenizer_bc = spark.sparkContext.broadcast(FakeTokenizer())

    from pyspark import Broadcast

    with patch.object(Broadcast, "value", new_callable=PropertyMock) as value:
        generate = build_text_generation_udf(model_bc, tokenizer_bc, "classify")
        value.assert_not_called()

    rows = spark.createDataFrame(
        [("good",), ("",), (None,)], schema="user_input STRING"
    ).select(generate("user_input").alias("generated"))

    assert [row.generated for row in rows.collect()] == [
        "generated::classify: good",
        "generated::classify: ",
        None,
    ]


def test_spark_udf_rejects_non_broadcast(spark) -> None:
    with pytest.raises(TypeError, match="model_bc must be a pyspark.Broadcast"):
        build_text_generation_udf(
            None, spark.sparkContext.broadcast(FakeTokenizer()), "p"
        )

    with pytest.raises(TypeError, match="tokenizer_bc must be a pyspark.Broadcast"):
        build_text_generation_udf(spark.sparkContext.broadcast(FakeModel()), None, "p")

    with pytest.raises(TypeError, match="system_prompt must be a string"):
        build_text_generation_udf(
            spark.sparkContext.broadcast(FakeModel()),
            spark.sparkContext.broadcast(FakeTokenizer()),
            None,  # type: ignore[arg-type]
        )


def test_reused_worker_caches_broadcast_values_across_tasks(spark) -> None:
    assert spark.sparkContext.getConf().get("spark.python.worker.reuse") == "true"
    model_bc = spark.sparkContext.broadcast(FakeModel(track_worker=True))
    tokenizer_bc = spark.sparkContext.broadcast(FakeTokenizer(track_worker=True))
    generate = build_text_generation_udf(model_bc, tokenizer_bc, "worker")

    rows = (
        spark.createDataFrame(
            [(str(index),) for index in range(6)], schema="user_input STRING"
        )
        .repartition(2)
        .select(generate("user_input").alias("generated"))
        .collect()
    )
    worker_instances = {tuple(row.generated.split("|")[1:]) for row in rows}

    assert len(worker_instances) == 1


@pytest.fixture(scope="module")
def spark():
    pytest.importorskip("pyspark")
    from pyspark.sql import SparkSession

    fake_module = Path(__file__).with_name("spark_fakes.py")
    session = (
        SparkSession.builder.master("local[1]")
        .appName("pysparky-ai-tests")
        .config("spark.ui.enabled", "false")
        .config("spark.python.worker.reuse", "true")
        .getOrCreate()
    )
    session.sparkContext.addPyFile(str(fake_module))
    session.sparkContext.setLogLevel("ERROR")
    yield session
    session.stop()
