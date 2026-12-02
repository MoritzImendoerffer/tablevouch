# Requirements for version 1

This page says what version 1 of the library must do, and how each point is checked. It is
written for the session that implements it. Read [`GLOSSARY.md`](GLOSSARY.md) and
[`ARCHITECTURE.md`](ARCHITECTURE.md) first.

**Status on 2026-12-02:** requirements only. No code of the library exists in this repository.

## 1. Purpose

Version 1 is a Python library, a command line and an HTTP service that

1. read each table region of a PDF with several readers,
2. store, per region, the reading that the evidence supports, with a **route**, a **basis**
   and, where no reading can be trusted, a **flag** with a reason,
3. keep every reading, so that routes can be computed again without a model (**replay**),
4. let a user change the readers and the route policy by configuration and measure the
   result with one evaluation kit,
5. run unchanged on a workstation, on Google Cloud, on AWS and on a Hetzner server.

The words "must", "should" and "may" mean: required for version 1; expected, and left out only
with a written reason; allowed.

## 2. What version 1 is not

- It is not a new table model. It trains nothing.
- It does not check flagged tables. It hands them over with everything a checker needs.
- It does not join tables over pages or rewrite footnotes. Docling's document is returned as
  Docling made it, with the library's tables and records.
- It promises an error rate only for a combination and a kind of document on which a judged
  sample exists. For everything else it reports that no rate is known.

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
| REQ-RUN-01 | Commands: `parse` (one PDF, a folder or a list), `replay`, `read-more`, `report`, `calibrate-guard`, `eval`, `serve`, `info` (prints the fingerprint and what it is made of). | Tests of each command on small inputs. |
| REQ-RUN-02 | A batch skips every document that is already stored under the same fingerprint, so a run that was stopped continues where it ended. | A test stops a batch and starts it again. |
| REQ-RUN-03 | A batch takes a page budget, a number of workers, a stop file (it ends between two documents), and a pause after every N documents. | Tests with a fake reader. |
| REQ-RUN-04 | A document that fails is listed with its cause and stores nothing. A partial result is never stored as a result. | Fault-injection test. |
| REQ-RUN-05 | Exit codes: 0 when every document was parsed; 3 when the run finished and some documents failed (they are listed); 1 for a crash. | Tests. |

### 3.9 HTTP service

| ID | Requirement | Check |
|---|---|---|
| REQ-API-01 | `POST /v1/jobs` takes a PDF (upload, or a key in the store) and answers with a job id. `GET /v1/jobs/{id}` gives the status; `GET /v1/jobs/{id}/result` the result. | API tests with a fake reader. |
| REQ-API-02 | `POST /v1/parse` parses a small PDF in one request. Its page limit and its time limit are settings; beyond them the answer is an error that names `/v1/jobs`. | API tests. |
| REQ-API-03 | `GET /healthz` says the process runs; `GET /readyz` says the readers are loaded or reachable; `GET /v1/info` gives the fingerprint, the readers and the versions. | API tests. |
| REQ-API-04 | The service keeps no state outside the store. Two instances behind one address must serve the same job. | A test with two instances and one store. |
| REQ-API-05 | Limits on file size and pages are settings. A request beyond them is refused before any parsing. | API tests. |
| REQ-API-06 | On a termination signal the service stops taking jobs, finishes or gives back the current document within a set time (10 seconds by default, the shortest notice a platform gives), and exits. A given-back document is parsed again later without harm (REQ-RUN-02). | A test sends the signal during a job. |
| REQ-API-07 | An optional API key in a header protects every endpoint except the health checks. Other authentication is left to the platform in front. | API tests. |
| REQ-API-08 | The OpenAPI description of the service is generated and published with the documentation. | Continuous integration. |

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

## 4. Other requirements

### 4.1 Hosting

The facts behind these points, per provider, are in [`HOSTING.md`](HOSTING.md).

| ID | Requirement | Check |
|---|---|---|
| REQ-HOST-01 | Two container images are built from one lock file: `cpu` (core, grid reader, service; no model library) and `gpu` (with the model libraries). Both run as a user without root rights. | The images build in continuous integration. |
| REQ-HOST-02 | Model weights are not part of the default image. They are loaded at start into a mounted folder, or put into the image by a build option. With the weights present the service must run without any network access. | A test starts the container with the network cut. |
| REQ-HOST-03 | Everything a deployment sets is an environment variable or one configuration file. The service listens on the port given in `PORT` (8080 by default). Logs are JSON lines on standard output. A metrics endpoint gives the counts per route and flag and the seconds per reader. | Tests. |
| REQ-HOST-04 | The reference combination must run on one GPU with 24 GB. The memory each reader needs is measured and documented, and a configuration that fits a 16 GB GPU is documented or stated to be impossible. | Measured on the reference machine; recorded in `HOSTING.md`. |
| REQ-HOST-05 | The pixel reader can run in a separate container behind an endpoint (`openai-vlm`), so that the service itself needs no GPU. | Gate 5 runs this layout once. |
| REQ-HOST-06 | The core and the service contain no code for one provider. Object storage is reached through the S3 protocol only. | Review; REQ-CORE-01. |
| REQ-HOST-07 | The repository holds a tested Docker Compose file for one machine, and written steps for one managed service on Google Cloud and one on AWS. | Gate 5. |
| REQ-HOST-08 | Start-up time (to `/readyz`) is measured for both images and documented, because a service that scales to zero pays it on every cold start. With the weights on a mounted folder or bucket it should stay under 4 minutes, the start-up limit of Cloud Run. | Measured; recorded in `HOSTING.md`. |

### 4.2 Quality, licences, security

| ID | Requirement | Check |
|---|---|---|
| REQ-QUAL-01 | The default installation and both default images contain only dependencies under permissive licences (MIT, BSD, Apache-2.0 and similar). A reader whose code or weights are under a copyleft or non-commercial licence may exist only as a separate, optional package that names the licence. | A licence report in continuous integration. |
| REQ-QUAL-02 | The unit tests of the origin's rules are ported (about 870 lines for the grid reader, the routes and the guard). The gate of the repository is the test suite without GPU plus the linters. Tests that need a GPU or a network are marked and reported separately. | Continuous integration. |
| REQ-QUAL-03 | A PDF is untrusted input. Limits on size and pages apply before parsing; each document has a time limit; temporary files are removed; the parser needs no network. | Tests with an oversized file, a broken file and a slow fake reader. |
| REQ-QUAL-04 | Every public function, class and command has a docstring. The pattern examples in `docs/patterns/examples/` run in continuous integration. | Continuous integration. |
| REQ-QUAL-05 | The public interface follows semantic versioning. Policy versions and schema versions are counted separately from the library's version. | Review. |
| REQ-QUAL-06 | No tracked file holds a credential, a home path or a name of a private repository. Notes that need them live in `docs/internal/`, which git ignores. | A scan in continuous integration. |

## 5. Gates

A gate is a check with a recorded result. The next milestone starts when its gate has passed.

| Gate | What must hold | Needs |
|---|---|---|
| **1. The port changes nothing** | Replayed from the origin's stored readings, the policy `reference` gives the same route and flag as stored, for every region that the origin stored under its final settings (its options hash `93d76944`): on 2026-12-02 the 44 PDFs of the second judged test (547 regions) and the 1,500 PDFs of the reference run (89,991 regions). The grid reader, run again on those PDFs, gives the same status and reasons for every region. | CPU, the PDFs, the stored files |
| **2. The pipeline changes nothing** | On 20 PDFs drawn with a seed from the second judged test, the full pipeline with the reference combination in process stores the same cells and records as the origin. | GPU, about 15 minutes |
| **3. An outside test with frozen rules** | The reference combination runs on Table-BRGM and ICDAR 2013 with no rule changed. The report of REQ-EVAL-01 to 03 exists. The owner sets the pass marks before the run. | GPU, under 1 hour |
| **4. Combinations can be compared** | The combinations A, B and C of [`READERS.md`](READERS.md), section 5, run through one trial: the reference; the reference with a second pixel reader from an unrelated maker through `openai-vlm`; the reference pixel reader with a second PDF-text reader. One comparison table exists. | GPU, hours, depending on the readers |
| **5. It runs elsewhere** | The same `gpu` image serves a job on the reference machine and on one cloud GPU instance. The Compose file works on a plain server. A batch that is stopped and started again loses nothing. Results are written to S3-compatible storage of two different providers. | one cloud account, a few hours of a GPU instance |
| **6. Ready to show** | The licence report is clean, the documentation builds, the scan of REQ-QUAL-06 is clean, and [`RULES_EVALUATION.md`](RULES_EVALUATION.md) is updated with what Gates 3 and 4 measured. | none |

## 6. Milestones

| # | Milestone | Covers | Ends with |
|---|---|---|---|
| M0 | Scaffold: packaging, linters, test runner, continuous integration, the pattern examples as tests | REQ-CORE-04, 05; REQ-QUAL-02, 04, 06 | a green pipeline on an empty library |
| M1 | The core: data model, settings and fingerprint, grid reader, comparison, repair, the `reference` policy, records, the importer, replay | REQ-CORE, REQ-GRID, REQ-POL-01 to 05, 07, REQ-REC, REQ-RPL-01, 02 | **Gate 1** |
| M2 | Readers and Docling: the interface, registry, guard, cache, the three reference adapters, the Docling stage, the watermark filter, `parse` and batches, the folder store | REQ-READ-01 to 03, 05 to 13; REQ-DOC; REQ-RUN; REQ-STO-01 (folder), 02 | **Gate 2** |
| M3 | Evaluation kit and the outside test | REQ-EVAL | **Gate 3** |
| M4 | Combinations: `openai-vlm`, a second PDF-text reader, `read-more`, the candidate policies, the combination trial | REQ-READ-03, 04; REQ-POL-06, 08; REQ-RPL-03; REQ-EVAL-06 | **Gate 4** |
| M5 | Service and hosting: the HTTP service, object storage, the two images, the deployment files | REQ-API; REQ-STO; REQ-HOST | **Gate 5** |
| M6 | Documentation and release checks | REQ-QUAL | **Gate 6** |

M3 and M5 do not depend on each other and may change places. M1 needs no GPU at all.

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
| 8 | Build the HTTP service, or run inside Docling's own service `docling-serve` ([`HOSTING.md`](HOSTING.md), section 6). | the start of M5 | check first whether docling-serve loads an outside table stage and can return the records; adopt it if both hold |
