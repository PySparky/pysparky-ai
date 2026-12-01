"""Picklable model and tokenizer substitutes for local Spark tests."""

import os

_MODEL_DESERIALIZATIONS = 0
_TOKENIZER_DESERIALIZATIONS = 0


class FakeTokenizer:
    def __init__(self, track_worker: bool = False) -> None:
        self.track_worker = track_worker
        self.worker_marker = "driver"

    def __getstate__(self) -> dict[str, bool]:
        return {"track_worker": self.track_worker}

    def __setstate__(self, state: dict[str, bool]) -> None:
        global _TOKENIZER_DESERIALIZATIONS
        _TOKENIZER_DESERIALIZATIONS += 1
        self.track_worker = state["track_worker"]
        self.worker_marker = f"{os.getpid()}:{_TOKENIZER_DESERIALIZATIONS}"

    def __call__(self, text: str, return_tensors: str) -> dict[str, str]:
        if return_tensors != "pt":
            raise ValueError("expected PyTorch tensors")
        encoded = {"prompt": text}
        if self.track_worker:
            encoded["tokenizer_marker"] = self.worker_marker
        return encoded

    def decode(self, sequence: str, skip_special_tokens: bool) -> str:
        if not skip_special_tokens:
            raise ValueError("special tokens must be skipped")
        return sequence


class FakeModel:
    def __init__(self, track_worker: bool = False) -> None:
        self.track_worker = track_worker
        self.worker_marker = "driver"

    def __getstate__(self) -> dict[str, bool]:
        return {"track_worker": self.track_worker}

    def __setstate__(self, state: dict[str, bool]) -> None:
        global _MODEL_DESERIALIZATIONS
        _MODEL_DESERIALIZATIONS += 1
        self.track_worker = state["track_worker"]
        self.worker_marker = f"{os.getpid()}:{_MODEL_DESERIALIZATIONS}"

    def generate(self, prompt: str, tokenizer_marker: str | None = None) -> list[str]:
        generated = f"generated::{prompt}"
        if self.track_worker:
            generated += f"|model={self.worker_marker}|tokenizer={tokenizer_marker}"
        return [generated]
