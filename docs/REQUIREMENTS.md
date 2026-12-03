# Requirements for version 1

This page says what version 1 of the library must do, and how each point is checked. It is
written for the session that implements it. Read [`GLOSSARY.md`](GLOSSARY.md) and
[`ARCHITECTURE.md`](ARCHITECTURE.md) first.

**Status on 2026-12-02:** requirements only. No code of the library exists in this repository.

**Extended on 2026-12-03** with a web page, batches of many PDFs, workers that stop themselves,
an estimate of the money spent with a cap, the output as Docling documents, and the security of
the service: sections 3.12 to 3.15 and 4.3, with changes to 3.9, 4.1, 5 and 6. The owner's eight
answers of that day are in section 7.

## 1. Purpose

Version 1 is a Python library, a command line and an HTTP service that

1. read each table region of a PDF with several readers,
2. store, per region, the reading that the evidence supports, with a **route**, a **basis**
   and, where no reading can be trusted, a **flag** with a reason,
3. keep every reading, so that routes can be computed again without a model (**replay**),
4. let a user change the readers and the route policy by configuration and measure the
   result with one evaluation kit,
5. run unchanged on a workstation, on Google Cloud, on AWS and on a Hetzner server,
6. give one owner a web page and an API to upload many PDFs at once, follow their progress and
   the money spent, and stop work at a cap,
7. return, for each PDF, a Docling document in which every table carries its route and flag.

The words "must", "should" and "may" mean: required for version 1; expected, and left out only
with a written reason; allowed.

## 2. What version 1 is not

- It is not a new table model. It trains nothing.
- It does not check flagged tables. It hands them over with everything a checker needs.
- It does not join tables over pages or rewrite footnotes. Docling's document is returned as
  Docling made it, with the library's tables and records.
- It promises an error rate only for a combination and a kind of document on which a judged
  sample exists. For everything else it reports that no rate is known.
- It has no user accounts. One owner holds one access key.
- It does not rent, start or stop machines. The owner starts workers, by hand or through a
  provider's batch service as [`COSTS.md`](COSTS.md) describes; each worker stops by itself.
- It does not read a provider's bill. The money it shows is an estimate, and the provider's own
  budget alert is the backstop.
- It sends no page of a document to a model service outside the owner's machines.

## 3. Functional requirements

### 3.1 Core

| ID | Requirement | Check |
|---|---|---|
| REQ-CORE-01 | The core packages (`model`, `settings`, `grid`, `compare`, `repair`, `policy`, `records`) must import only the Python standard library. | A test imports each core module in a process where every third-party import raises. |
| REQ-CORE-02 | The values of the data model ([architecture](ARCHITECTURE.md), "The data") must be immutable. | A test tries to assign to a field of each value and expects an error. |
| REQ-CORE-03 | All coordinates in the core are in points with the origin at the top left. Every conversion from a PDF library's system happens in a page source. | Tests of each page source on a page with a known box. |
| REQ-CORE-04 | The library must support Python 3.11, 3.12 and 3.13. | The test matrix of the continuous integration. |
| REQ-CORE-05 | The core must pass `ruff` and `mypy --strict`. | Continuous integration. |

### 3.2 Grid reader

| ID | Requirement | Check |
|---|---|---|
| REQ-GRID-01 | The grid reader must implement sections 3.1 to 3.4 of [`RULES.md`](RULES.md) with the reference thresholds. | The ported unit tests of the origin (the private project the rules come from, [glossary](GLOSSARY.md)) pass unchanged in meaning. Gate 1. |
| REQ-GRID-02 | Its inputs are plain values: a box, vertical and horizontal segments, words, marks. It must not import a PDF library. | REQ-CORE-01. |
| REQ-GRID-03 | Its reading must hold: taken or declined, every reason that applies, the rules it checked in order, the cells, the rule positions, one rectangle per cell, and the rows it left out. | Unit tests. |
| REQ-GRID-04 | A declined reading must still hold the grid that was found, with merged cells as cells, wherever rules 1, 2, 4 and 5 passed. The reference policy treats it as declined. Candidate policies use it as evidence (E2 of [`RULES_EVALUATION.md`](RULES_EVALUATION.md)). | Unit tests on a grid with a merged header cell. |
| REQ-GRID-05 | When the marks of rule 4 cannot be read, the reader must decline with `marks unreadable`. It must never skip a rule silently. | Unit test with marks set to "unreadable". |
| REQ-GRID-06 | The thresholds and the version of the grid rules are part of the settings and of the fingerprint. | REQ-REC-03. |
| REQ-GRID-07 | The grid reader should read a region in under 50 ms on one CPU core (median). The origin's prototype read 5,034 regions in 74 s. | A benchmark test, reported, not a gate. |

### 3.3 Readers

| ID | Requirement | Check |
|---|---|---|
| REQ-READ-01 | Every reader implements one interface: `name`, `version`, `family`, and `read(region) -> Reading`. A reading states `structure_from` and `text_from` ([tutorial](patterns/01_adapter.md)). | A conformance test suite that every adapter must pass with a fake region. |
| REQ-READ-02 | Readers are built from a configuration by name through a registry. A third-party package can add a reader through the entry-point group `tablevouch.readers` ([tutorial](patterns/05_registry.md)). | A test installs a dummy reader package and builds it by name. |
| REQ-READ-03 | Version 1 must ship these adapters: `grid`; `tableformer` (Docling's TableFormer V1, accurate mode, cell matching, a pinned model revision); `paddleocr-vl` (PaddleOCR-VL-1.6, in process); `openai-vlm` (any vision model behind an endpoint that speaks the OpenAI chat-completions protocol, with the prompt and the output parser set per model in the configuration). | Conformance tests; Gate 2 for the first three; Gate 4 for `openai-vlm`. |
| REQ-READ-04 | Version 1 should ship a second PDF-text reader, so that this role can be swapped too. The first candidate is Microsoft's Table Transformer v1.1 under the MIT licence ([`READERS.md`](READERS.md), section 4). | Conformance tests; Gate 4. |
| REQ-READ-05 | Parsers must turn OTSL, an HTML table and a Markdown table into cells with spans. A text that cannot be parsed gives the status `empty`, not an exception. | Unit tests, including broken input. |
| REQ-READ-06 | Each adapter must supply the clean-up of its own markup: a function from a cell's raw text to plain text, and the character map that the repair needs. The comparison and the repair must not contain a model's notation. | The reference policy's results do not change when the clean-up moves into the adapter (Gate 1). |
| REQ-READ-07 | The guard of [`RULES.md`](RULES.md), section 4, must be a wrapper that works with any reader whose answer has a length ([tutorial](patterns/04_decorator.md)). Its factor, slack and limit are settings of the wrapped reader. | Unit tests; Gate 1 for the reference values. |
| REQ-READ-08 | A command must measure a model's tokens per character on a set of regions and propose the guard's factor. A reader without a measured factor runs with the model's limit only, and its record says so. | Unit tests on made-up answers. Run once on the token counts that the origin stored for the reference pixel reader, with the origin's rule (1.1 times the largest ratio of tokens beyond the slack to characters); record the value beside the origin's 1.09. |
| REQ-READ-09 | Readings must be cached by document hash, page, box and the reader's own fingerprint. A reader runs once per region, however many policies or combinations use it. | A test counts model calls. |
| REQ-READ-10 | A reader must never raise into the pipeline. A model error, a timeout or an unparsable answer becomes a reading with the status `failed` or `empty` and a message. | Fault-injection tests. |
| REQ-READ-11 | A reader declares a `family`: its maker and model line, where models whose training labels were built from each other's output count as one family ([`READERS.md`](READERS.md), section 2). A policy accepts a confirming reading only from another family, unless the configuration allows the pair by name; the record then says so. | Unit tests of the policy. |
| REQ-READ-12 | A reader that calls an endpoint must have a timeout, a bounded number of retries, and greedy decoding (temperature 0). | Tests against a fake endpoint. |
| REQ-READ-13 | Every model revision is pinned by its hash, recorded, and part of the fingerprint. | REQ-REC-03. |

### 3.4 Route policy

| ID | Requirement | Check |
|---|---|---|
| REQ-POL-01 | A policy is an object with one function from the facts of a region and its readings to a decision. It must be pure: no file, no network, no clock ([tutorial](patterns/02_strategy.md)). | A test runs every policy twice on shuffled input and in a process without file or network access. |
| REQ-POL-02 | The policy `reference` must implement sections 1, 2, 3.3 and 5 of [`RULES.md`](RULES.md). | Gate 1. |
| REQ-POL-03 | A policy is an ordered chain of named rules. A decision lists the rules that were checked, in order ([tutorial](patterns/03_chain_of_rules.md)). | Unit tests. |
| REQ-POL-04 | Rules must ask for kinds of evidence (`structure_from`, `text_from`, `family`, status), never for a reader's name. | A test runs `reference` with the two readers renamed and gets the same routes. |
| REQ-POL-05 | A decision must record its basis: what confirmed the structure (a reader or `drawn_rules`), and where the characters come from (`pdf_text`, `ocr`, or a second reader). | Unit tests. |
| REQ-POL-06 | The changes E1, E2, E3 and E7 of [`RULES_EVALUATION.md`](RULES_EVALUATION.md) must be available as separate policies, off by default. Each is labelled "not validated" in every report until a judged sample for it is recorded. | Replay reports for each on the reference run. |
| REQ-POL-07 | The set of routes and flag reasons is closed and documented. Version 1 adds the reasons `reader_failed` and, in the candidate policies, `watermark_in_box` and `foreign_script`. | A test rejects an unknown reason. |
| REQ-POL-08 | A combination (readers, their roles, their order, the policy) is one configuration file. | The reference combination ships as a file; a test loads it. |

### 3.5 Records and storage format

| ID | Requirement | Check |
|---|---|---|
| REQ-REC-01 | For each document the library writes: the result (per region the record and the stored cells), the readings (every reading, with raw answers, and the grid that was found also when it was declined), and, with Docling, Docling's document. Files are gzip-compressed JSON. | Unit tests; a JSON Schema for each file is published in the repository. |
| REQ-REC-02 | Each file has a schema version. An importer must read the origin's stored files (its `run.json` schema 3, `readings.json`, `doc.raw.json`). | Gate 1 runs on imported files. |
| REQ-REC-03 | The fingerprint is computed from: the grid rules' version and thresholds, the policy's name and version, each reader's name, version, model revision, way of running and guard values, the page source's name and version, and the resolution of the pictures. Every record carries it ([tutorial](patterns/06_value_objects.md)). | A test changes each input in turn and expects a new fingerprint. |
| REQ-REC-04 | A document's id is derived from the hash of its bytes. | Unit test. |
| REQ-REC-05 | The same input and fingerprint must give byte-identical result files. Timings are kept in a separate file. | A test parses twice and compares. Model readers are compared in a GPU test. |

### 3.6 Replay

| ID | Requirement | Check |
|---|---|---|
| REQ-RPL-01 | `replay` computes the decisions again from stored readings under a given policy. It must not run a model and must not need a GPU or the PDF. | A test runs it in a process without model libraries. |
| REQ-RPL-02 | `replay` reports, for two policies, the regions whose route changes, counted by old and new route, and writes the list of moved regions for sampling. | Unit tests. |
| REQ-RPL-03 | `read-more` runs one further reader over the regions of stored results and adds its readings. Earlier readings are not computed again. | A test counts model calls. |

### 3.7 Docling integration

| ID | Requirement | Check |
|---|---|---|
| REQ-DOC-01 | The library provides a table stage for Docling's pipeline, registered through Docling's factory for table-structure models, so that a Docling user selects it by an option. | An integration test converts a PDF with Docling's `DocumentConverter`. |
| REQ-DOC-02 | Supported Docling versions are pinned in a range. The first supported version is 2.153.0 with docling-parse 7.28.0, the versions of the reference run. The one call into docling-parse's private decoder (the pieces of a drawn path) lives in one function that fails closed. | A compatibility set of at least 10 PDFs with known routes runs on every supported version. |
| REQ-DOC-03 | The watermark filter is an optional page backend. It records, per region, how many watermark words it removed from the box. | Ported tests. |
| REQ-DOC-04 | A table region whose box holds text-layer characters (counted after the watermark filter) is not sent to OCR. | Ported tests. |
| REQ-DOC-05 | `extract_tables(pdf)` returns the tables and records of a PDF without the caller touching Docling. | Integration test. |

### 3.8 Command line and batches

| ID | Requirement | Check |
|---|---|---|
| REQ-RUN-01 | Commands: `parse` (one PDF, a folder or a list), `replay`, `read-more`, `report`, `calibrate-guard`, `eval`, `serve`, `worker` (REQ-WRK-01), `info` (prints the fingerprint and what it is made of). | Tests of each command on small inputs. |
| REQ-RUN-02 | A batch skips every document that is already stored under the same fingerprint, so a run that was stopped continues where it ended. | A test stops a batch and starts it again. |
| REQ-RUN-03 | A batch takes a page budget, a number of workers, a stop file (it ends between two documents), and a pause after every N documents. | Tests with a fake reader. |
| REQ-RUN-04 | A document that fails is listed with its cause and stores nothing. A partial result is never stored as a result. | Fault-injection test. |
| REQ-RUN-05 | Exit codes: 0 when every document was parsed; 3 when the run finished and some documents failed (they are listed); 1 for a crash. | Tests. |

### 3.9 HTTP service

| ID | Requirement | Check |
|---|---|---|
| REQ-API-01 | Work is submitted as a **batch** of one or more PDFs. `POST /v1/batches` creates a batch; `POST /v1/batches/{id}/documents` adds one PDF per request, as an upload or as a key in the store; `GET /v1/batches/{id}` gives the progress; `GET /v1/batches/{id}/documents/{document_id}` gives one Docling document (REQ-OUT-01). A single PDF is a batch of one, created and started in one call. *(Changed 2026-12-03: the earlier `/v1/jobs` is merged into batches, so the service has one unit of work.)* | API tests with a fake reader. |
| REQ-API-02 | `POST /v1/parse` parses a small PDF in one request. Its page limit and its time limit are settings; beyond them the answer is an error that names `/v1/batches`. *Since 2026-12-03 the service parses nothing itself (REQ-SEC-04): the call creates a batch of one and waits for a worker, up to the time limit, then answers with the Docling document or with the batch's id. Whether to keep the call is open (section 7, question 20).* | API tests. |
| REQ-API-03 | `GET /healthz` says the process runs; `GET /readyz` says the service can take work (the store is reachable); `GET /v1/info` gives the fingerprint, the readers and the versions. A worker reports its readers as loaded in its first heartbeat. *(Changed 2026-12-03: the readers run in workers, not in the service.)* | API tests. |
| REQ-API-04 | The service keeps no state outside the store, so a restarted service continues every batch where it stopped. It may hold counts in memory and rebuilds them from the store at start. One instance runs at a time: it alone hands documents to workers. The store offers no atomic operation (REQ-STO-01), so two instances could give one document to two workers. *(Changed 2026-12-03: two instances behind one address are no longer required, because the service has one user.)* | A test restarts the service during a batch: no document is lost, none is parsed twice. |
| REQ-API-05 | Limits on file size and pages are settings. A request beyond them is refused before any parsing. | API tests. |
| REQ-API-06 | On a termination signal the service stops taking uploads, finishes the writes in progress within a set time (10 seconds by default, the shortest notice a platform gives), and exits. A worker on the same signal gives back its current document (REQ-WRK-06); a given-back document is parsed again later without harm (REQ-RUN-02). | A test sends the signal during an upload and during a document. |
| REQ-API-07 | Every endpoint needs the access key, sent as `Authorization: Bearer <key>`, except `/healthz`, `/readyz`, the API documentation and `/openapi.json`. The documentation holds no data, and the same description is published in the repository (REQ-API-08). The service refuses to start without a key unless it listens on the loopback address only. Workers use a separate worker token, which opens only the worker endpoints (REQ-WRK-02). *(Changed 2026-12-03: the key was optional.)* | API tests; a start test without a key on a non-loopback address fails. |
| REQ-API-08 | The OpenAPI description of the service is generated and published with the documentation. The service serves FastAPI's own documentation pages, Swagger UI at `/docs` and ReDoc at `/redoc`. Their scripts and styles are served by the service itself, as FastAPI's how-to "Custom Docs UI Static Assets" describes, because by default they load from a public CDN. The description at the top of `/docs` holds a quick start: a bulk upload with `curl`. | Continuous integration; the pages load with the network cut (REQ-HOST-02). |
| REQ-API-09 | `GET /v1/budget` gives the spend of the month, the caps, and the price and rate that the estimates use. `PUT /v1/budget` sets the monthly cap and the default batch cap (REQ-COST-04). | API tests. |
| REQ-API-10 | `GET /v1/batches/{id}/quote` gives the quote (REQ-COST-03). `POST /v1/batches/{id}/start` starts a batch, or refuses with the quote and the budget left (REQ-COST-05). `POST /v1/batches/{id}/cancel` and `DELETE /v1/batches/{id}` follow REQ-BAT-05 and REQ-BAT-06. `GET /v1/batches/{id}/download` gives the zip of REQ-OUT-02. | API tests with a fake reader. |

### 3.10 Store

| ID | Requirement | Check |
|---|---|---|
| REQ-STO-01 | Storage is a port with the operations `exists`, `read`, `write` and `list` ([tutorial](patterns/07_ports_and_adapters.md)). Adapters: a folder; S3-compatible object storage with a settable endpoint; memory, for tests. | The same test suite runs against every adapter (object storage against a local MinIO container). |
| REQ-STO-02 | The files of one document appear together or not at all: a marker file is written last, and a reader of the store ignores a document without it. | A test kills a write between two files. |
| REQ-STO-03 | No credential is read from a configuration file. Credentials come from the environment or from the machine's role. | Review; a test that a configuration with a secret is refused. |

### 3.11 Evaluation kit

| ID | Requirement | Check |
|---|---|---|
| REQ-EVAL-01 | Against a benchmark with reference tables, the kit reports a structure score and a content score per route (TEDS with and without content, as the benchmark defines them), with the number of tables per route. | Unit tests on hand-made tables with known scores. |
| REQ-EVAL-02 | It reports the flag's **catch rate** (of the tables below a score threshold, the share with a flag), the share of flagged tables that are above the threshold, and the share of tables without a flag together with their score. | Unit tests. |
| REQ-EVAL-03 | It reports each reader alone on the same regions, as the baseline. | Unit tests. |
| REQ-EVAL-04 | It draws a sample per route with a recorded seed, writes one packet per region (the picture, the stored cells, the words of the text layer; neither route nor flag), reads verdicts (`right`, `minor`, `wrong`), and tallies them with a one-sided 95% Clopper-Pearson bound. | Unit tests; the tally reproduces the origin's published tallies from its verdict files. |
| REQ-EVAL-05 | Loaders for two outside benchmarks: Table-BRGM and the ICDAR 2013 table competition ([`EVALUATION.md`](EVALUATION.md)). | Each loader's count of documents and tables equals the benchmark's own. |
| REQ-EVAL-06 | A **combination trial** takes several combination files, runs each reader once per region through the cache, replays each policy, and writes one comparison table. | Gate 4. |
| REQ-EVAL-07 | Every report names the fingerprint, the data set and its version, the number of tables, and the documents that failed. A failed document is listed and left out of every mean. | Review of the report template. |

### 3.12 Batches and workers

The service holds the queue; **workers** do the parsing. A worker is a container on a machine
with a GPU. It asks the service for a document, parses it, returns the files, and asks again.
It stops by itself when there is no work. The service never starts or stops a machine.

| ID | Requirement | Check |
|---|---|---|
| REQ-BAT-01 | A batch holds a name, the ids of its documents (REQ-REC-04), the fingerprint of its combination, an optional cap, a status (`open`, `running`, `paused`, `finished`, `cancelled`) with its reason, and its times. It is one object in the store. | Unit tests. |
| REQ-BAT-02 | A document already stored under the batch's fingerprint is not parsed again and costs nothing (REQ-RUN-02). The quote and the progress count it as "already parsed". | A test adds a parsed PDF to a new batch and counts reader calls. |
| REQ-BAT-03 | Documents are handed out first in, first out: batches by start time, documents in the order they were added. | Unit tests. |
| REQ-BAT-04 | The progress of a batch gives: documents waiting, parsing, done and failed; pages done of all pages; tables per route and per flag reason; the cost so far, the quote, and a new estimate from the pages that remain; the time left at the measured rate. A change shows within 10 seconds. | API tests with a fake reader. |
| REQ-BAT-05 | Cancelling a batch starts no further document from it. Documents that are running finish and are stored. | Tests. |
| REQ-BAT-06 | Deleting a batch removes the batch and, for each of its documents that no other batch holds, the PDF, the result, the readings and the Docling document. Nothing expires by itself (the owner, 2026-12-03). | A test deletes one of two batches that share a document. |
| REQ-WRK-01 | A worker is the `gpu` image started with `tablevouch worker`. It needs three settings: the service's address, the worker token, and its own price per hour (REQ-COST-01). It runs one or more parse processes (REQ-RUN-03; the reference run used 3 on one 24 GB GPU). | Tests with a fake reader. |
| REQ-WRK-02 | A worker takes a document with `POST /v1/worker/claim`, reports with `POST /v1/worker/heartbeat` every 30 seconds, and returns the files with `PUT /v1/worker/results/{document_id}`. The worker token opens these three endpoints and no other. | API tests. |
| REQ-WRK-03 | A worker holds no store credential and not the access key. It receives each PDF from the service and returns its files to the service. A worker that a malicious PDF takes over can then reach nothing in the store except its current document. | A test runs a worker without store settings. |
| REQ-WRK-04 | A claim is a lease, and each heartbeat renews it. After 3 missed heartbeats (90 seconds) the lease ends: the document goes back to the queue. The web page shows the worker as "no heartbeat", with the warning that its machine may still be billing. A late result for an ended lease is stored only if no other result for that document and fingerprint exists. | Tests with a fake clock. |
| REQ-WRK-05 | A worker exits after `TABLEVOUCH_IDLE_STOP_MINUTES` without a document (default 15). It also exits after `TABLEVOUCH_MAX_LIFE_HOURS` of running (default 12), once its current document is finished. The container never powers off its machine, because it runs without privileges. The start-up script of [`COSTS.md`](COSTS.md) powers the machine off, or deletes it, when the container exits. | Tests with a fake reader and short timers. |
| REQ-WRK-06 | On a termination signal a worker gives back its current document and exits within 10 seconds (REQ-API-06). A spot machine gets 30 seconds of notice or less on Google Cloud by default, and 2 minutes on AWS ([`COSTS.md`](COSTS.md)). A given-back document is parsed again from its start. | A test sends the signal during a document. |
| REQ-WRK-07 | A worker loads the model weights from a mounted folder (REQ-HOST-02). It needs no network other than the path to the service. | The network test of REQ-HOST-02, with only the service reachable. |

### 3.13 Spend and budget

The service cannot read a provider's bill: bills arrive hours later, and reading them would
need code for each provider (REQ-HOST-06). It estimates instead, from what the workers
report, and stops handing out work at a cap.

| ID | Requirement | Check |
|---|---|---|
| REQ-COST-01 | The service estimates the money spent from what workers report: each machine's time, from its start (the operating system's uptime) to its last heartbeat, times the price per hour its worker was started with. Machine time is kept per machine start, keyed by the operating system's boot id. A worker that restarts on a running machine, or a second worker on the same machine, therefore does not count the machine twice. Every view and every answer that shows the amount calls it an estimate. | Unit tests with a fake clock, including a worker restart on one machine. |
| REQ-COST-02 | Each heartbeat interval of a machine is either shared equally among the documents its worker was parsing in that interval, or counted as start-up and idle time when there were none. A document's cost is the sum of its shares. A machine with 3 parse processes thus costs its price once, not three times. The estimate is summed per batch and per calendar month (UTC). It is stored as one record per machine start and one per finished document, so a sum is a listing of the store (REQ-STO-01). | Unit tests. |
| REQ-COST-03 | Before a batch starts, the service gives a **quote**: the pages to parse (without documents already parsed), the machine hours (pages divided by the rate), and the cost (hours times the price). The rate is pages per machine hour: the pages of the last 50 documents this deployment finished, divided by the machine time they were given under REQ-COST-02. Until 5 are finished, the rate is a setting, by default 2,470: the rate of the reference machine with 3 parse processes ([`HOSTING.md`](HOSTING.md), section 1). The price is that of the workers online, or a setting when none is online. The quote names the rate and the price it used. Pages are counted at upload (REQ-SEC-04). | Unit tests. |
| REQ-COST-04 | There are two caps. The monthly cap must be set: the service does not start without it. A cap per batch is optional. The owner changes both on the web page or with `PUT /v1/budget`, and each change is stored with its time. The environment gives the first value of the monthly cap; a value set later on the page or through the API is kept in the store and wins after a restart. Fixed monthly costs, such as the machine of the service, are a setting. They are shown beside the estimate and are not counted against a cap. | API tests, including a restart after a change. |
| REQ-COST-05 | A batch does not start when its quote is above its cap or above the money left this month. The answer gives both numbers. | API tests. |
| REQ-COST-06 | When the money left is below the estimated cost of the next document, the service hands out no further document and marks the waiting batches `paused` with the reason. Money left means the month's for every batch, and a batch's own for that batch. Running documents finish and are stored. Raising a cap, or a new month, resumes them. | Tests with a fake reader and a fake clock. |
| REQ-COST-07 | The overshoot past a cap has two parts: the estimate error of the documents that were running, and the idle stop time of each running worker times its price. At 15 minutes and $0.42 an hour, the second part is $0.11 per worker. The pause message states both. | Review of the message; a unit test of the bound. |
| REQ-COST-08 | The estimate cannot see: a machine that stopped reporting; a machine that is powered off but not deleted (its disks, and on Hetzner the whole server); storage; network traffic. [`COSTS.md`](COSTS.md) lists these and tells the owner to set the provider's budget alert. | Review. |

### 3.14 Output

| ID | Requirement | Check |
|---|---|---|
| REQ-OUT-01 | For each PDF the result is a Docling document (JSON). Every table item in it carries the library's record in its metadata, as custom fields in the namespace `tablevouch`. At least four fields: `tablevouch__route`, `tablevouch__flag` (the reason, or null), `tablevouch__basis` and `tablevouch__fingerprint`. Checked on docling-core 2.108.0 on 2026-12-03: `TableItem.meta` is a `FloatingMeta`, which accepts fields named `<namespace>__<name>` through `set_custom_field` (`docling_core/types/doc/common/meta.py`). The fields survive a JSON round trip. | A round-trip test; Docling's own loader reads the file. |
| REQ-OUT-02 | The download of a batch is one zip. It holds one `<name>.docling.json` for each parsed PDF, and `batch.json` with: the counts per route and flag reason, the cost estimate, the fingerprint, and the failed documents with their causes. Names in the zip come from the uploads' names, made safe: no folder part, no `..`, no duplicate. The readings are a second, optional download, for replay and later checks. Both downloads are streamed, not built in memory (the owner, 2026-12-03). | API tests, including an upload named `../x.pdf`. |

One side effect, seen on docling-core 2.108.0: Docling's default Markdown export prints the
values of the custom fields as plain lines below each table. Version 1 offers no Markdown
download; the user documentation mentions the effect.

### 3.15 Web page

| ID | Requirement | Check |
|---|---|---|
| REQ-UI-01 | The service serves one web page for the owner, with five views: sign in, upload, batches, one batch, and settings. Each view links to the API documentation (REQ-API-08). | A test loads each view. |
| REQ-UI-02 | The page is static HTML, CSS and plain JavaScript, served by the service. It needs no build step, no framework and no CDN, and adds no dependency to the project. Every request it makes goes to the service's own address. | The page works with the network cut; a test lists the requests of each view. |
| REQ-UI-03 | Upload: the owner drops files or a folder, or chooses files. Each file goes in its own request, at most 4 at a time, with progress per file. A file above the size limit (REQ-API-05) is refused before it is sent, with its name and size. A proxy in front of the service can set a lower limit; Cloud Run's is 32 MiB ([`HOSTING.md`](HOSTING.md)). | A browser test with 20 files. |
| REQ-UI-04 | After the upload each file shows the result of its check. The result is one of: ready, with its pages; already parsed; refused, with the reason (not a PDF, encrypted, unreadable, too large, too many pages). The view then shows the quote (REQ-COST-03) and how it was computed. The start button is disabled when REQ-COST-05 would refuse, and the view says why. | A browser test. |
| REQ-UI-05 | Batches: for each batch, its status with the reason of a pause, documents and pages done, flagged tables of all tables, cost so far against the quote, and time left. Beside the batches: the workers (price, state, current document and page, last heartbeat, time up) and the month's spend against the cap. The view asks for news every 5 seconds and holds no open connection. | A browser test with a fake reader. |
| REQ-UI-06 | One batch: the count per route, with a one-line meaning of each route. A table of the batch's documents gives pages, status, tables, flagged tables, cost and a download link. The status names the cause of a failure, and says "parsed again" after a lost worker. The table sorts by most flagged and filters failed and waiting documents. Buttons: download all (REQ-OUT-02), cancel, and delete, which asks for a confirmation that names what is deleted. | A browser test. |
| REQ-UI-07 | Settings: the two caps can be changed. Everything else is shown, not edited, as the deployment set it: prices, rate, fixed costs, idle stop, longest life, address, limits, the rule for model endpoints, version and fingerprint. The key and the token are never shown. | A browser test. |
| REQ-UI-08 | The page works with a keyboard alone, labels every field, keeps text at a contrast of at least 4.5:1, and never shows a status by colour alone. | A check by hand before each release, with its result recorded. |

A mockup of these views, with example data, was made on 2026-12-03; the owner holds its link.

## 4. Other requirements

### 4.1 Hosting

The facts behind these points, per provider, are in [`HOSTING.md`](HOSTING.md).

| ID | Requirement | Check |
|---|---|---|
| REQ-HOST-01 | Two container images are built from one lock file: `cpu` (core, grid reader, service; no model library) and `gpu` (with the model libraries). Both run as a user without root rights. | The images build in continuous integration. |
| REQ-HOST-02 | Model weights are not part of the default image. They are loaded at start into a mounted folder, or put into the image by a build option. With the weights present the service must run without any network access. | A test starts the container with the network cut. |
| REQ-HOST-03 | Everything a deployment sets is an environment variable or one configuration file. The service listens on the port given in `PORT` (8080 by default). Logs are JSON lines on standard output. A metrics endpoint gives the counts per route and flag and the seconds per reader. | Tests. |
| REQ-HOST-04 | The reference combination must run on one GPU with 24 GB. The memory each reader needs is measured and documented, and a configuration that fits a 16 GB GPU is documented or stated to be impossible. | Measured on the reference machine; recorded in `HOSTING.md`. |
| REQ-HOST-05 | The pixel reader can run in a separate container behind an endpoint (`openai-vlm`), so that a worker can run without a GPU of its own. *(Changed 2026-12-03: the service never needs a GPU, because workers parse.)* | Gate 5 runs this layout once. |
| REQ-HOST-06 | The core and the service contain no code for one provider. Object storage is reached through the S3 protocol only. | Review; REQ-CORE-01. |
| REQ-HOST-07 | The repository holds a tested Docker Compose file for one machine (the service and one worker), and written steps for workers on spot machines of Google Cloud and of AWS, started by hand and through each provider's batch service ([`COSTS.md`](COSTS.md)). | Gate 5. |
| REQ-HOST-08 | Start-up time is measured and documented: for the service, to `/readyz`; for a worker, from the machine's start to its first claim. A worker pays its start-up on every start (REQ-COST-02). With the weights on a mounted folder or bucket it should stay under 4 minutes, the start-up limit of Cloud Run. | Measured; recorded in `HOSTING.md`. |
| REQ-HOST-09 | [`COSTS.md`](COSTS.md), the cost guide, gives for each provider: where workers cost least, a start-up script that runs the worker and then powers the machine off or deletes it, how to set the provider's budget alert, and what the service's estimate cannot see (REQ-COST-08). | Gate 5 runs the script of one provider once. |
| REQ-HOST-10 | No file of the repository publishes a port on a public address. The Compose file binds the service to 127.0.0.1. The owner reaches it through an SSH tunnel or a VPN; workers on other machines reach it over a private network (the owner, 2026-12-03). | A test reads the Compose file; review. |
| REQ-HOST-11 | The service runs in the `cpu` image without a GPU, so its machine can be small. Its memory use with 10,000 documents in the store is measured. | Measured; recorded in `HOSTING.md`. |

### 4.2 Quality, licences, security

| ID | Requirement | Check |
|---|---|---|
| REQ-QUAL-01 | The default installation and both default images contain only dependencies under permissive licences (MIT, BSD, Apache-2.0 and similar). A reader whose code or weights are under a copyleft or non-commercial licence may exist only as a separate, optional package that names the licence. | A licence report in continuous integration. |
| REQ-QUAL-02 | The unit tests of the origin's rules are ported (about 870 lines for the grid reader, the routes and the guard). The gate of the repository is the test suite without GPU plus the linters. Tests that need a GPU or a network are marked and reported separately. | Continuous integration. |
| REQ-QUAL-03 | A PDF is untrusted input. Limits on size and pages apply before parsing; each document has a time limit; temporary files are removed; the parser needs no network. | Tests with an oversized file, a broken file and a slow fake reader. |
| REQ-QUAL-04 | Every public function, class and command has a docstring. The pattern examples in `docs/patterns/examples/` run in continuous integration. | Continuous integration. |
| REQ-QUAL-05 | The public interface follows semantic versioning. Policy versions and schema versions are counted separately from the library's version. | Review. |
| REQ-QUAL-06 | No tracked file holds a credential, a home path or a name of a private repository. Notes that need them live in `docs/internal/`, which git ignores. | A scan in continuous integration. |

### 4.3 Security of the service

The service has one user, who reaches it over a private network (section 7, decisions 9 and
16). The main risks are a leaked key, a malicious PDF, and money spent by mistake. The last is
handled by section 3.13.

| ID | Requirement | Check |
|---|---|---|
| REQ-SEC-01 | The access key and the worker token are at least 32 random bytes each. They come from the environment (REQ-STO-03), are compared in constant time, and never appear in a log, an answer or the page. | Tests; a scan of the logs of a test batch. |
| REQ-SEC-02 | The web page keeps the key in the tab's session storage and sends it as a header. It sets no cookie, so a page of another site cannot send a request with the owner's rights. A wrong key is answered after a delay of 1 second. There is no lockout by address: through an SSH tunnel every request comes from the loopback address, so a lockout would lock out the owner. A key of 32 random bytes cannot be guessed in any case. | API tests. |
| REQ-SEC-03 | Every view is sent with a content security policy: scripts, styles, images and connections from the service's own address only, and no framing (`frame-ancestors 'none'`). Also `X-Content-Type-Options: nosniff` and `Referrer-Policy: no-referrer`. FastAPI's Swagger UI page starts with one inline script; its policy allows that one script by its hash, and nothing else inline. File names are shown as text, never as HTML. | Tests of the headers; a test uploads a file named `<img src=x onerror=alert(1)>.pdf`. |
| REQ-SEC-04 | The service never parses a PDF in its own process. The check at upload runs in a child process with a time limit of 10 seconds and a memory limit of 1 GB. It tests that the first bytes are `%PDF-`, that the file opens, that it is not encrypted, and counts its pages. A file is stored under its hash (REQ-REC-04). Its name is kept as data and never used as a path. | Tests with a broken, an encrypted, an oversized and a slow file. |
| REQ-SEC-05 | A worker's container runs as a user without root rights, with a read-only root file system, all Linux capabilities dropped, `no-new-privileges`, and a memory limit. Its only network is the path to the service (REQ-WRK-07). | A test reads the Compose file's settings. |
| REQ-SEC-06 | The reader `openai-vlm` refuses an endpoint whose address is not private: loopback, RFC 1918, RFC 6598 (used by some VPNs), or a name that resolves to one of these. Page images never leave the owner's machines (the owner, 2026-12-03). The images also set the variables that turn off model-hub downloads and telemetry, such as `HF_HUB_OFFLINE=1`. | Tests with a public and a private address; the network test of REQ-HOST-02. |
| REQ-SEC-07 | Between machines, the service and its workers talk over a provider's private network or a tunnel (SSH or WireGuard), never over the public internet. Version 1 accepts plain HTTP inside one provider's private network, and [`COSTS.md`](COSTS.md) says so. | Review. |
| REQ-SEC-08 | Base images are pinned by digest. Continuous integration scans both images for known vulnerabilities and reports every finding of severity high or critical. | Continuous integration. |
| REQ-SEC-09 | Logs hold document ids. They never hold file names, document text, table cells, the key or the token. | A scan of the logs of a test batch. |

## 5. Gates

A gate is a check with a recorded result. The next milestone starts when its gate has passed.

| Gate | What must hold | Needs |
|---|---|---|
| **1. The port changes nothing** | Replayed from the origin's stored readings, the policy `reference` gives the same route and flag as stored, for every region that the origin stored under its final settings (its options hash `93d76944`): on 2026-12-02 the 44 PDFs of the second judged test (547 regions) and the 1,500 PDFs of the reference run (89,991 regions). The grid reader, run again on those PDFs, gives the same status and reasons for every region. | CPU, the PDFs, the stored files |
| **2. The pipeline changes nothing** | On 20 PDFs drawn with a seed from the second judged test, the full pipeline with the reference combination in process stores the same cells and records as the origin. | GPU, about 15 minutes |
| **3. An outside test with frozen rules** | The reference combination runs on Table-BRGM and ICDAR 2013 with no rule changed. The report of REQ-EVAL-01 to 03 exists. The owner sets the pass marks before the run. | GPU, under 1 hour |
| **4. Combinations can be compared** | The combinations A, B and C of [`READERS.md`](READERS.md), section 5, run through one trial: the reference; the reference with a second pixel reader from an unrelated maker through `openai-vlm`; the reference pixel reader with a second PDF-text reader. One comparison table exists. | GPU, hours, depending on the readers |
| **5. It serves, and it runs elsewhere** | **On one machine**, with the Compose file: the web page uploads a folder of 20 PDFs, shows the quote, and the batch finishes. A batch whose quote is above its cap is refused. A batch that reaches its cap pauses, and resumes when the cap is raised. A worker that gets a termination signal during a document loses nothing. A service that is stopped and started again during a batch loses nothing and parses nothing twice (REQ-API-04). **Elsewhere:** the same `gpu` image runs as a worker on a spot machine of one cloud, started by the script of [`COSTS.md`](COSTS.md). The machine powers off after the idle stop; the record gives the times from the provider's console. The Compose file works on a plain server. Results are written to S3-compatible storage of two different providers. | the GPU for about 1 hour; one cloud account and a few hours of a spot GPU machine |
| **6. Ready to show** | The licence report is clean, the documentation builds, the scan of REQ-QUAL-06 is clean, and [`RULES_EVALUATION.md`](RULES_EVALUATION.md) is updated with what Gates 3 and 4 measured. | none |

## 6. Milestones

| # | Milestone | Covers | Ends with |
|---|---|---|---|
| M0 | Scaffold: packaging, linters, test runner, continuous integration, the pattern examples as tests | REQ-CORE-04, 05; REQ-QUAL-02, 04, 06 | a green pipeline on an empty library |
| M1 | The core: data model, settings and fingerprint, grid reader, comparison, repair, the `reference` policy, records, the importer, replay | REQ-CORE, REQ-GRID, REQ-POL-01 to 05, 07, REQ-REC, REQ-RPL-01, 02 | **Gate 1** |
| M2 | Readers and Docling: the interface, registry, guard, cache, the three reference adapters, the Docling stage, the watermark filter, `parse` and batches, the folder store | REQ-READ-01 to 03, 05 to 13; REQ-DOC; REQ-RUN; REQ-STO-01 (folder), 02 | **Gate 2** |
| M3 | Evaluation kit and the outside test | REQ-EVAL | **Gate 3** |
| M4 | Combinations: `openai-vlm`, a second PDF-text reader, `read-more`, the candidate policies, the combination trial | REQ-READ-03, 04; REQ-POL-06, 08; REQ-RPL-03; REQ-EVAL-06 | **Gate 4** |
| M5 | Service and hosting: the HTTP service, the web page, batches and workers, spend and budget, the Docling output, object storage, the two images, the deployment files, the cost guide | REQ-API; REQ-UI; REQ-BAT; REQ-WRK; REQ-COST; REQ-OUT; REQ-SEC; REQ-STO; REQ-HOST | **Gate 5** |
| M6 | Documentation and release checks | REQ-QUAL | **Gate 6** |

**The order since 2026-12-03 (the owner): M0, M1, M2, M5, M3, M4, M6.** The numbers are names
and do not change. M5 needs one PDF parsed end to end, which Gate 2 proves. M3 and M4 do not
need M5. M1 needs no GPU at all. Most of M5 can be built and tested on a CPU with a fake
reader; only Gate 5 needs a GPU.

## 7. Decisions that wait for the owner

| # | Question | Needed by | The note's suggestion |
|---|---|---|---|
| 1 | The name. `tablevouch` is a working name; no package index was checked. | M0 | keep it until a release is planned |
| 2 | The licence of the library. | M0 | **Decided on 2026-12-02 by the owner: MIT** ([`LICENSE`](../LICENSE)). The note had suggested Apache-2.0 for its patent clause |
| 3 | The pass marks of Gate 3. | before Gate 3 runs | set them on the flag's catch rate and on the score of tables without a flag, not on one total score |
| 4 | Which combination is the default after Gate 4. | after Gate 4 | the reference combination, unless another one is better on the outside test and on a judged sample |
| 5 | Which of E1, E2, E3, E7 become part of the default policy. | after their judged samples | E3 at once (it only adds flags); the others by their samples |
| 6 | GPU time: Gates 2 to 5 need a GPU that the origin's conversion occupies until its batches end. | M2 | run Gate 2 and 3 between two batches; each needs under an hour |
| 7 | Whether and when the repository becomes public. | Gate 6 | after Gate 3, with its numbers |
| 8 | Build the HTTP service, or run inside Docling's own service `docling-serve` ([`HOSTING.md`](HOSTING.md), section 6). | the start of M5 | check first whether docling-serve loads an outside table stage and can return the records; adopt it if both hold. *Since 2026-12-03 the service must also hold the web page, the batches, the budget and the worker queue (sections 3.12 to 3.15). As far as is known, docling-serve has none of these, so at most a worker could run inside it. Not verified.* |

**Decided on 2026-12-03 by the owner**, in two rounds of questions. Each answer was the
option the questions recommended.

| # | Question | Decision |
|---|---|---|
| 9 | Who uses the service? | One owner, one access key, one budget. No accounts. |
| 10 | Who starts and stops the GPU machines? | The owner, by hand or through a provider's batch service, from [`COSTS.md`](COSTS.md). Workers stop by themselves after an idle time. The service stays free of provider code (REQ-HOST-06). |
| 11 | What counts as money spent, and what happens at the cap? | An estimate: worker machine time, idle time included, times a configured price. A quote before each batch; a batch above the money left is refused. At the cap no new document starts; running ones finish. Raising the cap resumes. The provider's budget alert is the backstop. |
| 12 | May page pictures go to a paid model service outside? | No. `openai-vlm` only reaches a model server the owner runs (REQ-SEC-06). |
| 13 | How long are PDFs and results kept? | Until the owner deletes a batch. Nothing expires by itself (REQ-BAT-06). |
| 14 | What does a batch's download hold? | One Docling JSON per PDF, zipped, with `batch.json`; the readings as a separate download (REQ-OUT-02). |
| 15 | When is the service built? | Right after M2 (section 6). |
| 16 | Where is the service reachable? | On a private network only: an SSH tunnel or a VPN for the owner, a private network for workers (REQ-HOST-10). |

**Open since 2026-12-03:**

| # | Question | Needed by | The suggestion |
|---|---|---|---|
| 17 | The default values: idle stop 15 minutes, longest life of a worker 12 hours, heartbeat 30 seconds, lease end after 90 seconds, the upload's check 10 seconds and 1 GB, a 1-second delay after a wrong key. | the start of M5 | keep them until Gate 5 measures otherwise |
| 18 | Design choices made by the assistant on 2026-12-03, each for simplicity or safety, that the owner did not ask for by name: (a) `/v1/jobs` merged into batches (REQ-API-01); (b) one instance of the service instead of two (REQ-API-04); (c) the key required instead of optional (REQ-API-07); (d) the service parses nothing, and every PDF and result passes through it to and from the workers, which hold no store credential (REQ-WRK-03, REQ-SEC-04); (e) the monthly cap must be set (REQ-COST-04); (f) the API documentation is readable without the key (REQ-API-07); (g) the web page is tested in a browser, which adds a test-only dependency such as Playwright (Apache-2.0) (REQ-UI-03 to 07). | the start of M5 | keep them |
| 20 | Keep `POST /v1/parse` (REQ-API-02)? With workers it no longer parses in the request; it waits for a worker. | the start of M5 | keep it as a waiting call on a batch of one; it costs little and serves scripts that want one answer |
| 19 | Plain HTTP between workers and the service inside one provider's private network (REQ-SEC-07). | Gate 5 | accept it for version 1; use a WireGuard tunnel when workers and service are at different providers |
