"""Picklable model and tokenizer substitutes for local Spark tests."""


class FakeTokenizer:
    def __call__(self, text: str, return_tensors: str) -> dict[str, str]:
        if return_tensors != "pt":
            raise ValueError("expected PyTorch tensors")
        return {"prompt": text}

    def decode(self, sequence: str, skip_special_tokens: bool) -> str:
        if not skip_special_tokens:
            raise ValueError("special tokens must be skipped")
        return sequence


class FakeModel:
    def generate(self, prompt: str) -> list[str]:
        return [f"generated::{prompt}"]
