"""Decorator: a guard and a cache are wrapped around any reader without changing it.

Run: python docs/patterns/examples/04_decorator.py
Plain Python, no dependency.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Protocol


@dataclass(frozen=True)
class Reading:
    reader: str
    status: str  # "read" or "cut"
    text: str


class TableReader(Protocol):
    name: str

    def read(self, region: dict) -> Reading: ...


class LoopingModel:
    """A generative model that sometimes repeats a row until it hits its token limit."""

    name = "vision-model"
    calls = 0

    def read(self, region: dict) -> Reading:
        LoopingModel.calls += 1
        answer = "Dose|5 mg\n" + ("Route|oral\n" * (40 if region.get("hard") else 1))
        return Reading(self.name, "read", answer)


class Guarded:
    """Decorator 1: bounds an answer by the amount of text the region can hold.

    A table cannot hold much more text than the PDF shows in its box. An answer far beyond
    that bound is a loop: it is cut to one copy of the repeated tail and marked "cut", so the
    route rules flag it instead of storing it.
    """

    def __init__(self, inner: TableReader, factor: float = 1.1, slack: int = 20) -> None:
        self.inner, self.factor, self.slack = inner, factor, slack
        self.name = inner.name

    def read(self, region: dict) -> Reading:
        reading = self.inner.read(region)
        bound = int(self.factor * region["chars_in_box"]) + self.slack
        if len(reading.text) <= bound:
            return reading
        lines = reading.text.splitlines(keepends=True)
        while len(lines) > 1 and lines[-1] == lines[-2]:
            lines.pop()
        return replace(reading, status="cut", text="".join(lines))


class Cached:
    """Decorator 2: a reader's answer for a region is computed once and kept."""

    def __init__(self, inner: TableReader, store: dict) -> None:
        self.inner, self.store = inner, store
        self.name = inner.name

    def read(self, region: dict) -> Reading:
        key = (self.name, region["id"])
        if key not in self.store:
            self.store[key] = self.inner.read(region)
        return self.store[key]


if __name__ == "__main__":
    reader: TableReader = Cached(Guarded(LoopingModel()), store={})
    easy = {"id": "p1-t1", "chars_in_box": 30}
    hard = {"id": "p2-t1", "chars_in_box": 30, "hard": True}
    for region in (easy, hard, hard):
        r = reader.read(region)
        print(f"{region['id']}: status {r.status}, {len(r.text)} characters")
    print("the model ran", LoopingModel.calls, "times for 3 requests")
    assert reader.read(hard).status == "cut" and LoopingModel.calls == 2
