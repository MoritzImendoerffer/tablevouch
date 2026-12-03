# Architecture

This page describes how version 1 is built: its parts, the data that flows between them, and
the principles that every part follows. The numbered requirements are in
[`REQUIREMENTS.md`](REQUIREMENTS.md); the words are in [`GLOSSARY.md`](GLOSSARY.md).

## What the library does, in one paragraph

A table extractor returns one table per region and gives no sign of how far to trust it. This
library reads each table region with several **readers**, compares their **readings**, stores
the reading that the evidence supports, and records why, as a **route**. Where no reading can
be trusted, it stores the best one with a **flag** and a reason. The claim it makes is narrow
and checkable: tables without a flag are wrong at a measured, published rate.

## The flow

```mermaid
flowchart LR
    PDF[PDF] --> SRC[Page source<br/>words, drawn rules, page picture]
    PDF --> FIND[Region finder<br/>layout model]
    SRC --> REG[Table region]
    FIND --> REG
    REG --> GRID[Grid reader<br/>no model]
    REG --> R1[PDF-text reader<br/>behind an adapter]
    REG --> R2[Pixel reader<br/>behind an adapter]
    GRID --> READS[Readings]
    R1 --> READS
    R2 --> READS
    READS --> POL[Route policy<br/>ordered rules]
    POL --> DEC[Decision<br/>route, flag, basis]
    DEC --> OUT[Stored table + record]
    READS --> KEEP[All readings kept]
    KEEP -. replay .-> POL
```

1. A **page source** gives, for a page, the words of the text layer with their boxes, the
   drawn rules, and a picture of any box.
2. A **region finder** gives the table regions of a page. In version 1 this is Docling's
   layout model.
3. Each configured **reader** returns a **reading** for the region, or declines.
4. The **route policy** turns the readings into a **decision**.
5. The stored table, the decision and every reading are written through a **store**.
6. **Replay** runs step 4 again on stored readings, without step 3.

## The parts

| Part | Package | Depends on | Holds |
|---|---|---|---|
| Core | `tablevouch` (`model`, `settings`, `grid`, `compare`, `repair`, `policy`, `records`) | the standard library only | the value objects, the grid reader, the comparison of readings, the repair of characters, the route policies, the fingerprint |
| Readers | `tablevouch.readers` | the core; each adapter its own model library | the reader interface, the registry, the guard and the cache, one adapter per model |
| Page sources | `tablevouch.sources` | the core; `docling-parse` | words, drawn rules and pictures from a PDF |
| Docling integration | `tablevouch.docling` | Docling | a table stage for Docling's pipeline, and the watermark filter |
| Store | `tablevouch.store` | the core; `boto3` for object storage | a folder, S3-compatible object storage, memory for tests |
| Pipeline | `tablevouch.pipeline`, `tablevouch.cli` | all of the above | convert a PDF, run a batch, replay |
| Service | `tablevouch.service` | the pipeline; FastAPI | the HTTP interface, the web page, the queue of batches, the spend estimate and the caps |
| Worker | `tablevouch.worker` | the pipeline | takes documents from the service, parses them, returns the files, and exits when idle |
| Evaluation kit | `tablevouch.eval` | the pipeline; scoring libraries | scores per route, the flag's catch rate, judged samples, benchmark loaders |

Installing `tablevouch` alone gives the core. Each other part is an optional extra
(`tablevouch[docling]`, `[models]`, `[service]`, `[s3]`, `[eval]`), so a user who only wants
the grid reader or the route rules installs no model library.

## The data

All of these are immutable values ([tutorial](patterns/06_value_objects.md)).

| Value | Fields |
|---|---|
| `Box` | left, top, right, bottom, in points, origin at the top left |
| `Word` | text, box, the four corners (for slanted text) |
| `Segment` | a drawn rule: its position across, its start and end along |
| `Cell` | row, column, row span, column span, text, optional box |
| `TableRegion` | document id, page, box, page size, the words in the box, the vertical and horizontal rules, the short marks, the count of text-layer characters, a function that renders the picture at a given resolution |
| `Reading` | reader name and version, status (`read`, `declined`, `empty`, `cut`, `failed`), reasons, cells, `structure_from` (`drawn_rules` or `model`), `text_from` (`pdf_text`, `ocr` or `pixels`), the raw answer, seconds |
| `Decision` | route, flag reason, the name of the stored reading, `basis`, the rules that were checked in order, the count of repaired characters |
| `TableRecord` | the region's page and box, the decision, one line per reader, the fingerprint |
| `Settings` | the grid thresholds, the policy name and version, each reader's name, version and model revision |

Two fields of `Reading` carry the idea of the whole design. `structure_from` and `text_from`
say **what kind of evidence a reading is**, and the route rules ask for kinds of evidence, never
for a model's name:

| Reader | `structure_from` | `text_from` | What can be wrong |
|---|---|---|---|
| Grid reader | `drawn_rules` | `pdf_text` | nothing a model invents; it declines when the grid is not simple and complete |
| PDF-text reader (TableFormer, Table Transformer) | `model` | `pdf_text`, or `ocr` on a region without a text layer | the structure |
| Pixel reader (PaddleOCR-VL and others) | `model` | `pixels` | the structure and the characters |

## The principles

1. **The core imports only the standard library.** The rules run and are tested without a
   model, a GPU or a PDF library ([ports and adapters](patterns/07_ports_and_adapters.md)).
2. **A decision is a pure function of the readings and the policy.** The same readings and the
   same policy give the same decision on any machine. This is what makes replay possible
   ([strategy](patterns/02_strategy.md)).
3. **When in doubt, flag.** A reader that cannot read declines. A check that cannot run counts
   as failed. An unreadable input never becomes a trusted output.
4. **Every reading is kept**, also the ones that were not stored as the table. A later check
   and a later policy need them, and a second parse costs GPU hours.
5. **Every record names its fingerprint.** An error rate is published for a fingerprint, and a
   result with another fingerprint does not inherit it
   ([value objects](patterns/06_value_objects.md)).
6. **Readers are swapped by configuration, not by code.** A new model is one adapter and one
   entry in the registry ([adapter](patterns/01_adapter.md), [registry](patterns/05_registry.md)).
7. **Model quirks live in the adapter.** The rules see clean cells and a status
   ([decorator](patterns/04_decorator.md)).
8. **Rules run in a fixed, recorded order.** Each record lists the rules that were checked
   ([chain of rules](patterns/03_chain_of_rules.md)).
9. **No rule is tuned on a benchmark that later scores it.**

## How readers run

A reader adapter may run its model in two ways:

- **In process.** The adapter loads the model with its library (for example `transformers`).
  Simple, and what the reference results were made with. Each worker process holds its own
  copy of the weights.
- **Behind a model server.** The adapter sends the picture to an HTTP endpoint that speaks the
  OpenAI chat-completions protocol, such as a vLLM container. One copy of the weights serves
  every worker, the server batches requests, and the GPU can sit in another container or on
  another machine.

The second way matters for hosting and for speed: in the reference run of 124,052 pages, the
pixel reader took 112 of 132 worker-hours (7.4 seconds per region, 54,326 regions). The two
ways can give slightly different text for the same picture, so each has its own fingerprint.

## How the service runs

*Added 2026-12-03 ([`REQUIREMENTS.md`](REQUIREMENTS.md), sections 3.12 to 3.15 and 4.3).*

```mermaid
flowchart LR
    OWNER[Owner: browser or script] -- SSH tunnel or VPN --> SVC
    SVC[Service, cpu image<br/>web page, API, queue, budget] <--> STORE[(Store)]
    W1[Worker, gpu image] -- claim, heartbeat, results --> SVC
    W2[Worker, gpu image] -- claim, heartbeat, results --> SVC
```

- **One owner, one service.** The service holds the queue, the web page and the budget. It runs
  without a GPU and keeps its state in the store, so a restart loses nothing. One instance runs
  at a time, because only it hands out documents.
- **Workers pull.** A worker asks the service for a document, parses it, and returns the files.
  It holds no store credential, so a worker taken over by a malicious PDF reaches nothing but
  its current document.
- **The service never starts a machine.** The owner starts workers, by hand or through a
  provider's batch service ([`COSTS.md`](COSTS.md)). A worker exits after an idle time, and its
  machine's start-up script powers the machine off or deletes it.
- **Money is estimated, not read.** Workers report their machine time and their price per
  hour. The service quotes a batch before it starts and hands out no document beyond a cap.
- **The output is a Docling document.** Each table carries its route and flag in its metadata,
  under the namespace `tablevouch`.

## What version 1 leaves out

- Joining a table's regions over pages, footnote marks, and other post-processing of a whole
  document. Docling's document and the library's records are returned as they are.
- The later check of flagged tables.
- A region finder of its own. Version 1 uses Docling's layout model.
- Page sources other than `docling-parse`. The port exists; a second adapter is later work.
- Voting among three or more readers. The policy takes the first confirming reading.
