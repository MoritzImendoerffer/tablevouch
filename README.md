# tablevouch

**Reads the tables of a PDF with several readers, and says which tables it can vouch for.**

> **Status, 2026-12-02: requirements and design only.** This repository holds the documents
> from which version 1 will be built. There is no library code yet. `tablevouch` is a working
> name.

## The idea

A table extractor returns one table per region of a page and gives no sign of how far to
trust it. In regulatory, financial or scientific documents a single wrong digit matters, and
no extractor is right every time: in a recent comparison of 15 tools, none passed 90% on the
benchmark's score ([sources](docs/EVALUATION.md#6-sources)).

This library does not try to be a better extractor. It reads each table region with several
**readers** that fail in different ways, compares what they return, and stores the reading
that the evidence supports, together with the reason:

| Route | The stored table is | Trusted |
|---|---|---|
| `grid` | read from the lines the PDF draws and the PDF's own text, without a model | yes |
| `agree` | the reading of two independent readers that return the same cells | yes |
| `repaired` | one reader's table, with a few characters corrected from the PDF's own text | yes |
| `flagged` | the best reading available, marked with the reason why it could not be confirmed | no: look at it |
| `text` | not a table at all | |

Every reading is kept, also the rejected ones, so a person or a stronger model can check a
flagged table later without parsing again, and a new rule can be tried on stored readings in
seconds.

## What is known so far

The rules come from a conversion of documents of the European Medicines Agency, where they
were tested twice on PDFs that no rule had seen, with every sampled table compared with its
page:

| Route | Wrong tables in the judged samples | Upper bound (95%) |
|---|---|---|
| `grid` | 4 of 120 | 7.5% |
| `agree` | 4 of 120 | 7.5% |
| `repaired` | 2 of 62 | 9.8% |
| `flagged` | 30 of 60 | |

On a run of 1,500 PDFs with 89,991 table regions, 42.8% of the regions were flagged. Reducing
that share without losing the error rates above is the main open task
([`docs/RULES_EVALUATION.md`](docs/RULES_EVALUATION.md)).

These numbers hold for one combination of readers and one kind of document. Whether they hold
elsewhere is not known. Version 1 exists to find out and to make the answer checkable.

## The documents

| Page | Answers |
|---|---|
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | What do the words mean? |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | What are the parts, and which principles do they follow? |
| [`docs/RULES.md`](docs/RULES.md) | Which rules decide a route? |
| [`docs/RULES_EVALUATION.md`](docs/RULES_EVALUATION.md) | Are the rules good, and where can they improve? |
| [`docs/READERS.md`](docs/READERS.md) | Which models can be readers, and which combinations are tested first? |
| [`docs/EVALUATION.md`](docs/EVALUATION.md) | How is a claim measured, and how are combinations compared? |
| [`docs/HOSTING.md`](docs/HOSTING.md) | What does it take to run on Google Cloud, AWS or Hetzner? |
| [`docs/COSTS.md`](docs/COSTS.md) | How do I pay for GPU time only while documents are parsed, and what does the service's cap not see? |
| [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md) | What must version 1 do, and how is each point checked? |
| [`docs/patterns/`](docs/patterns/README.md) | Which design patterns are used, each with a short tutorial and a runnable example |

## The plan

Seven milestones, each closed by a gate with a recorded result
([`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md), sections 5 and 6). Since 2026-12-03 the
service comes right after the pipeline:

1. **M0** the scaffold.
2. **M1** the core without any model. *Gate 1: the ported rules give the stored route for
   every one of 90,538 stored regions.*
3. **M2** the readers and the Docling integration. *Gate 2: the pipeline stores the same
   tables as the origin.*
4. **M5** the service: a web page for uploading many PDFs, their progress, the money spent and
   a cap; workers on spot machines that stop by themselves; Docling documents as output.
   *Gate 5: it serves a batch on one machine, and a worker runs on a cloud spot machine.*
5. **M3** the evaluation kit. *Gate 3: an outside benchmark, with the rules frozen.*
6. **M4** other readers and candidate rules. *Gate 4: three combinations compared in one
   table.*
7. **M6** documentation and release checks.

## Try the examples

The pattern tutorials come with small programs that need only Python:

```bash
python docs/patterns/examples/03_chain_of_rules.py
```

## Licence

[MIT](LICENSE).
