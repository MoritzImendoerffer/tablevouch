# Tutorial 1: Adapter

**Example:** [`examples/01_adapter.py`](examples/01_adapter.py). Run it with
`python docs/patterns/examples/01_adapter.py`.

## The pattern in two sentences

An adapter is a thin wrapper that gives an existing thing the interface that the rest of the
program expects. The thing itself is not changed, and the program never sees it directly.

## The problem here

The library compares the readings of several table models. The models have nothing in common:

- a vision model takes a picture and answers with an HTML table, or with OTSL, or with
  Markdown, and writes a raised mark as LaTeX;
- a structure model takes a picture and answers with cell boxes and no text; the text must be
  collected from the PDF's words inside each box;
- the grid reader takes lines and words and uses no model at all.

If the route rules knew these differences, every new model would mean editing the rules, and
the rules are the part whose error rates were measured.

## The example

One interface, which is all the rules know:

```python
class TableReader(Protocol):
    name: str
    text_from: Literal["pdf_text", "pixels"]

    def read(self, region: dict) -> Reading: ...
```

Two made-up models with different outputs, and one adapter for each. The adapter for the
structure model fills each predicted box with the PDF's words:

```python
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
```

The caller treats both alike:

```python
readings = [reader.read(region) for reader in readers]
```

Output:

```text
vision-model     text from pixels    ((0, 0, 'Dose'), (0, 1, '5 mg'), (1, 0, 'Route'), (1, 1, 'oral'))
structure-model  text from pdf_text  ((0, 0, 'Dose'), (0, 1, '5 mg'), (1, 0, 'Route'), (1, 1, 'oral'))
the two readings hold the same cells: True
```

## In the library

- Every reader implements `TableReader` (`REQ-READ-01`). Version 1 ships the adapters `grid`,
  `tableformer`, `paddleocr-vl` and `openai-vlm` (`REQ-READ-03`).
- An adapter owns everything that is special about its model: the prompt, the parser of the
  answer, the clean-up of its markup, the guard's values (`REQ-READ-05` to `08`).
- A reading says where its structure and its text come from. That is the only thing the rules
  ask about a reader ([`ARCHITECTURE.md`](../ARCHITECTURE.md), "The data").
- Page sources are adapters too: `docling-parse` gives lines and words in its own coordinate
  system, and the adapter turns them into the core's (`REQ-CORE-03`).

## How to add a reader

1. Write a class with `name`, `version`, `family` and `read(region)`.
2. In `read`, call the model, parse its answer into cells, and return a `Reading` with a
   status. Catch every error of the model and return the status `failed` (`REQ-READ-10`).
3. Supply the function that turns a cell's raw text into plain text.
4. Register the class under a name ([tutorial 5](05_registry.md)).
5. Run the conformance tests of `REQ-READ-01` against it.

## When not to use it

Do not wrap something that already has the interface you need, and do not put decisions into
an adapter. An adapter translates. The moment it decides whether a table is trustworthy, a
rule has moved to a place where no test of the rules will find it.
