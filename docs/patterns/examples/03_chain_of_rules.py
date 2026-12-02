"""Chain of responsibility: rules are tried in a fixed order, and the first one that answers wins.

Run: python docs/patterns/examples/03_chain_of_rules.py
Plain Python, no dependency.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Decision:
    route: str
    flag: str = ""
    checked: tuple[str, ...] = ()  # every rule that was asked, in order: the audit trail


@dataclass
class Evidence:
    """What is known about one table before the rules run."""

    frame_only: bool = False          # the PDF draws one frame and no inner line
    grid_cells: dict | None = None    # cells read from the drawn lines, or None when declined
    primary: dict | None = None       # the first model's cells
    second: dict | None = None        # the second model's cells
    notes: list[str] = field(default_factory=list)


Rule = Callable[[Evidence], Decision | None]  # a rule answers, or passes with None


def text_rule(e: Evidence) -> Decision | None:
    return Decision("text") if e.frame_only else None


def grid_rule(e: Evidence) -> Decision | None:
    return Decision("grid") if e.grid_cells is not None else None


def cut_rule(e: Evidence) -> Decision | None:
    return Decision("flagged", "answer_cut") if not e.primary else None


def second_reading_rule(e: Evidence) -> Decision | None:
    return Decision("flagged", "no_second_reading") if e.second is None else None


def agreement_rule(e: Evidence) -> Decision | None:
    if set(e.primary) != set(e.second):
        return Decision("flagged", "structure_differs")
    return Decision("agree") if e.primary == e.second else None


def fallback_rule(e: Evidence) -> Decision | None:
    return Decision("flagged", "characters_differ")  # the last rule always answers


CHAIN: tuple[Rule, ...] = (text_rule, grid_rule, cut_rule, second_reading_rule, agreement_rule, fallback_rule)


def decide(evidence: Evidence, chain: tuple[Rule, ...] = CHAIN) -> Decision:
    checked = []
    for rule in chain:
        checked.append(rule.__name__)
        decision = rule(evidence)
        if decision is not None:
            return Decision(decision.route, decision.flag, tuple(checked))
    raise RuntimeError("a chain must end with a rule that always answers")


if __name__ == "__main__":
    cells = {(0, 0): "Dose", (0, 1): "5 mg"}
    cases = {
        "a framed note": Evidence(frame_only=True),
        "a fully ruled table": Evidence(grid_cells=cells),
        "two models agree": Evidence(primary=cells, second=dict(cells)),
        "the models differ": Evidence(primary=cells, second={(0, 0): "Dose 5 mg"}),
        "no second reading": Evidence(primary=cells),
    }
    for name, evidence in cases.items():
        d = decide(evidence)
        print(f"{name:20} -> {d.route:8} {d.flag:18} after {len(d.checked)} rules")
    assert decide(cases["a fully ruled table"]).checked == ("text_rule", "grid_rule")
    assert decide(cases["the models differ"]).flag == "structure_differs"
