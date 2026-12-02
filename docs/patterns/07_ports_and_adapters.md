# Tutorial 7: Ports and adapters

**Example:** [`examples/07_ports.py`](examples/07_ports.py). Run it with
`python docs/patterns/examples/07_ports.py`.

Other names for the same idea are *hexagonal architecture* and *dependency inversion*.

## The pattern in two sentences

The core of a program states what it needs from the outside as small interfaces, called ports.
Everything that talks to the outside world, such as files, networks, models and clouds, is an
adapter that fits a port, and the core never imports one.

## The problem here

Three demands meet in this library:

- **The rules must be testable anywhere.** They carry the measured error rates. Their tests
  must run in seconds on a laptop, without a GPU, a model download or a PDF library.
- **The service must run on Google Cloud, on AWS and on a Hetzner server** without code that
  differs between them.
- **The parts that change fastest are at the edges.** Docling releases often, and one function
  of this library calls a private part of its PDF decoder. Models are replaced every few
  months.

If the core imported Docling, a model library or a cloud's storage client, all three demands
would fail at once.

## The example

The port says what the core needs from storage, and nothing about where the bytes go:

```python
class Store(Protocol):
    def exists(self, key: str) -> bool: ...
    def write(self, key: str, data: bytes) -> None: ...
    def read(self, key: str) -> bytes: ...
```

The core logic uses the port and imports no storage library:

```python
def convert(doc_id: str, store: Store, parse) -> str:
    key = f"{doc_id}/run.json"
    if store.exists(key):
        return "skipped"  # a second run, or a restart after an interruption, costs nothing
    store.write(key, json.dumps(parse(doc_id)).encode())
    return "parsed"
```

Two adapters, a folder and memory, run the same logic:

```text
MemoryStore  ['parsed', 'skipped'] stored: {'doc_id': 'doc-a', 'tables': 3}
FolderStore  ['parsed', 'skipped'] stored: {'doc_id': 'doc-a', 'tables': 3}
```

An adapter for S3-compatible object storage has the same three methods. With a settable
endpoint, one such adapter reaches AWS S3, Google Cloud Storage and Hetzner Object Storage
([`HOSTING.md`](../HOSTING.md), section 5).

## The ports of the library

| Port | What the core asks for | Adapters in version 1 |
|---|---|---|
| Reader | a reading of a region | `grid`, `tableformer`, `paddleocr-vl`, `openai-vlm` ([tutorial 1](01_adapter.md)) |
| Page source | the words, the drawn rules and a picture of a box | `docling-parse` |
| Region finder | the table regions of a page | Docling's layout model |
| Store | exists, read, write, list | a folder, S3-compatible storage, memory |

`REQ-CORE-01` makes the boundary a test: the core modules are imported in a process in which
every third-party import raises an error.

## What it buys, in numbers

- Gate 1 replays 89,991 stored regions through the ported rules on a CPU. With the rules tied
  to the models, the same check would need the 132 worker-hours of the original run.
- The origin's rule tests, about 870 lines, run without Docling or torch because its rules
  were already written this way.

## When not to use it

A port for something that will never have a second adapter is ceremony. The test is the same
as for every pattern here: is there a second implementation today, or a concrete need for one?
For storage there are three, for readers four. For the log format there is one, and it gets no
port.
