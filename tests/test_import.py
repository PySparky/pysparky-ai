import subprocess
import sys


def test_base_import_does_not_load_optional_backends() -> None:
    code = """
import sys
import pysparky_ai
import pysparky_ai.huggingface

for module in ("pyspark", "transformers", "torch"):
    assert not any(
        name == module or name.startswith(f"{module}.")
        for name in sys.modules
    ), f"{module} loaded while importing pysparky_ai"
"""
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
