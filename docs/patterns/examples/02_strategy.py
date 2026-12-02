"""Strategy: the route policy is an object that can be swapped, and a decision can be replayed.

Run: python docs/patterns/examples/02_strategy.py
Plain Python, no dependency.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

Cells = dict[tuple[int, int], str]  # (row, column) -> text


@dataclass(frozen=True)
class Decision:
    route: str
    flag: str = ""


class RoutePolicy(Protocol):
    """A strategy: the same question, several ways to answer it."""

    name: str

    def decide(self, primary: Cells, second: Cells | None) -> Decision: ...


class ReferencePolicy:
    """Store the first reading only when a second, independent reading has the same cells."""

    name = "reference"

    def decide(self, primary: Cells, second: Cells | None) -> Decision:
        if second is None:
            return Decision("flagged", "no_second_reading")
        if set(primary) != set(second):
            return Decision("flagged", "structure_differs")
        if primary != second:
            return Decision("flagged", "characters_differ")
        return Decision("agree")


class TrustEverythingPolicy:
    """What a parser without checks does. Useful as the baseline of a comparison."""

    name = "trust-everything"

    def decide(self, primary: Cells, second: Cells | None) -> Decision:
        return Decision("unchecked")


def replay(stored_readings: list[tuple[Cells, Cells | None]], policy: RoutePolicy) -> dict[str, int]:
    """Decide again from stored readings. No model runs, so a new policy costs seconds."""
    counts: dict[str, int] = {}
    for primary, second in stored_readings:
        decision = policy.decide(primary, second)
        key = decision.flag or decision.route
        counts[key] = counts.get(key, 0) + 1
    return counts


if __name__ == "__main__":
    table = {(0, 0): "Dose", (0, 1): "5 mg"}
    stored = [
        (table, dict(table)),                              # both readers agree
        (table, {(0, 0): "Dose", (0, 1): "5 rng"}),        # one misread "mg"
        (table, {(0, 0): "Dose 5 mg"}),                    # one joined two cells
        (table, None),                                     # the second reader gave nothing
    ]
    for policy in (ReferencePolicy(), TrustEverythingPolicy()):
        print(f"{policy.name:17} {replay(stored, policy)}")
    assert replay(stored, ReferencePolicy()) == {"agree": 1, "characters_differ": 1, "structure_differs": 1,
                                                 "no_second_reading": 1}
