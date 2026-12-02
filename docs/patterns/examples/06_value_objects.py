"""Value objects and a fingerprint: settings cannot change after a run starts, and every result names them.

Run: python docs/patterns/examples/06_value_objects.py
Plain Python, no dependency.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import FrozenInstanceError, asdict, dataclass, replace


@dataclass(frozen=True)
class GridSettings:
    rule_min_length: float = 4.0   # points
    cluster_distance: float = 2.5  # points


@dataclass(frozen=True)
class Settings:
    """Everything that can change a result: rule thresholds, reader names and versions."""

    rules_version: str = "3"
    grid: GridSettings = GridSettings()
    readers: tuple[tuple[str, str], ...] = (("structure-model", "1.0"), ("vision-model", "1.6"))


def fingerprint(settings: Settings) -> str:
    """Eight hex characters that change whenever any setting changes."""
    canonical = json.dumps(asdict(settings), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()[:8]


@dataclass(frozen=True)
class TableRecord:
    """One table's result. It carries the fingerprint of the settings that produced it."""

    page: int
    route: str
    flag: str
    settings: str


if __name__ == "__main__":
    tested = Settings()
    record = TableRecord(page=7, route="agree", flag="", settings=fingerprint(tested))
    print("tested settings:", fingerprint(tested), record)

    try:
        tested.grid.rule_min_length = 6.0  # type: ignore[misc]
    except FrozenInstanceError:
        print("a frozen value cannot be edited in place")

    tuned = replace(tested, grid=replace(tested.grid, rule_min_length=6.0))
    print("tuned settings: ", fingerprint(tuned), "(a new value, a new fingerprint)")
    assert fingerprint(tested) == fingerprint(Settings())  # equal values, equal fingerprint
    assert fingerprint(tuned) != fingerprint(tested)
