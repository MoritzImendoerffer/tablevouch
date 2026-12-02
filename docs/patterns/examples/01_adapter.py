"""Adapter: two table models with different native outputs behind one interface.

Run: python docs/patterns/examples/01_adapter.py
Plain Python, no dependency. The two "models" are fakes that return fixed answers.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal, Protocol

Cell = tuple[int, int, str]  # row, column, text


@dataclass(frozen=True)
class Reading:
    """What every reader returns, whatever model sits behind it."""

    reader: str
    text_from: Literal["pdf_text", "pixels"]
    cells: tuple[Cell, ...]


class TableReader(Protocol):
    """The one interface the route rules know."""

    name: str
    text_from: Literal["pdf_text", "pixels"]

    def read(self, region: dict) -> Reading: ...


# --- two models as their makers ship them: each with its own input and output -------------

def vision_model_generate(image: bytes) -> str:
    """A vision model: takes a picture, answers with an HTML table."""
    return "<table><tr><td>Dose</td><td>5 mg</td></tr><tr><td>Route</td><td>oral</td></tr></table>"


def structure_model_predict(image: bytes) -> list[dict]:
    """A structure model: takes a picture, answers with cell boxes and no text."""
    return [{"row": 0, "col": 0, "box": (0, 0, 50, 10)}, {"row": 0, "col": 1, "box": (50, 0, 100, 10)},
            {"row": 1, "col": 0, "box": (0, 10, 50, 20)}, {"row": 1, "col": 1, "box": (50, 10, 100, 20)}]


# --- one adapter per model: all model-specific code lives here ----------------------------

class VisionModelReader:
    name = "vision-model"
    text_from = "pixels"

    def read(self, region: dict) -> Reading:
        html = vision_model_generate(region["image"])
        rows = re.findall(r"<tr>(.*?)</tr>", html)
        cells = tuple((r, c, text) for r, row in enumerate(rows)
                      for c, text in enumerate(re.findall(r"<td>(.*?)</td>", row)))
        return Reading(self.name, self.text_from, cells)


class StructureModelReader:
    name = "structure-model"
    text_from = "pdf_text"

    def read(self, region: dict) -> Reading:
        cells = []
        for cell in structure_model_predict(region["image"]):
            left, top, right, bottom = cell["box"]
            inside = [w["text"] for w in region["words"] if left <= w["x"] < right and top <= w["y"] < bottom]
            cells.append((cell["row"], cell["col"], " ".join(inside)))
        return Reading(self.name, self.text_from, tuple(cells))


# --- the caller sees readers, never models -------------------------------------------------

def same_cells(a: Reading, b: Reading) -> bool:
    return sorted(a.cells) == sorted(b.cells)


if __name__ == "__main__":
    region = {"image": b"...", "words": [{"text": "Dose", "x": 5, "y": 5}, {"text": "5", "x": 55, "y": 5},
                                         {"text": "mg", "x": 70, "y": 5}, {"text": "Route", "x": 5, "y": 15},
                                         {"text": "oral", "x": 55, "y": 15}]}
    readers: list[TableReader] = [VisionModelReader(), StructureModelReader()]
    readings = [reader.read(region) for reader in readers]
    for reading in readings:
        print(f"{reading.reader:16} text from {reading.text_from:9} {reading.cells}")
    print("the two readings hold the same cells:", same_cells(*readings))
    assert same_cells(*readings)
