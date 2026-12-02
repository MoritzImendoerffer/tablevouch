"""Registry and factory: a pipeline is built from a configuration that names its readers.

Run: python docs/patterns/examples/05_registry.py
Plain Python, no dependency.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

_READERS: dict[str, Callable[..., Any]] = {}


def register(name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Put a reader class into the registry under a name. Used as a decorator."""
    def add(factory: Callable[..., Any]) -> Callable[..., Any]:
        if name in _READERS:
            raise ValueError(f"a reader named {name!r} is registered already")
        _READERS[name] = factory
        return factory
    return add


def build(name: str, **options: Any) -> Any:
    """The factory: a name and its options become a reader."""
    try:
        factory = _READERS[name]
    except KeyError:
        raise ValueError(f"unknown reader {name!r}; registered: {sorted(_READERS)}") from None
    return factory(**options)


@register("grid")
class GridReader:
    text_from = "pdf_text"

    def __init__(self, min_rule_length: float = 4.0) -> None:
        self.min_rule_length = min_rule_length


@register("vision-model")
class VisionModelReader:
    text_from = "pixels"

    def __init__(self, endpoint: str, model: str) -> None:
        self.endpoint, self.model = endpoint, model


def build_pipeline(config: dict) -> list[Any]:
    """Readers in the order the configuration lists them."""
    return [build(entry["reader"], **entry.get("options", {})) for entry in config["readers"]]


if __name__ == "__main__":
    config = {"readers": [
        {"reader": "grid"},
        {"reader": "vision-model", "options": {"endpoint": "http://localhost:8000/v1", "model": "some-vlm"}},
    ]}
    for reader in build_pipeline(config):
        print(type(reader).__name__, vars(reader))
    try:
        build("tableformer")
    except ValueError as error:
        print("error:", error)
    assert [type(r).__name__ for r in build_pipeline(config)] == ["GridReader", "VisionModelReader"]
