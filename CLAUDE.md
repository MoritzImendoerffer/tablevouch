# CLAUDE.md

Guidance for Claude Code in this repository.

## What this is

`tablevouch` (a working name) will be a Python library that reads the tables of a PDF with
several readers and marks the tables it cannot vouch for. **On 2026-12-02 the repository holds
requirements and design documents only.** If the folder `docs/internal/` exists on your
machine, start with `docs/internal/START_HERE.md`: it gives the reading order and the first
steps. That folder holds the owner's local notes and is not part of the repository. Without
it, start with `README.md` and `docs/REQUIREMENTS.md`.

## Where things are

| Path | Holds |
|---|---|
| `README.md` | the idea and the plan on one page |
| `docs/REQUIREMENTS.md` | what version 1 must do, a check for every point, the gates, the milestones, the owner's open decisions |
| `docs/ARCHITECTURE.md`, `docs/RULES.md`, `docs/GLOSSARY.md` | the design, the rules to implement, the words |
| `docs/RULES_EVALUATION.md`, `docs/READERS.md`, `docs/EVALUATION.md`, `docs/HOSTING.md` | the evidence and the background of the requirements |
| `docs/COSTS.md` | the cost guide: workers on spot machines, the start-up script, what the service's cap cannot see |
| `docs/patterns/` | one tutorial and one runnable example per design pattern |
| `docs/internal/` | local notes that name private repositories and paths; git ignores the folder, and nothing in it is ever committed |
| `docs/eval/` | one dated page per measurement or gate result (create it with the first one) |

## Rules

1. **Build what `docs/REQUIREMENTS.md` asks for, in the order of its milestones.** If something
   seems missing or wrong, write it down as a question and ask the owner. Do not add a
   feature, an option or a dependency on your own.
2. **Port first, improve later.** Until Gate 1 has passed, no rule, threshold or order of
   rules changes.
3. **The origin repository is read-only, and its machine's GPU is taken** until its conversion
   ends (`docs/internal/ORIGIN.md`). Ask before any run that needs the GPU, pays for a model
   or a cloud machine, or deletes anything, with the counts, the hours and the amount.
4. **Check a third-party interface against the installed version before using it.** Name the
   version and the file you read.
5. **A number comes from a recorded run.** It names the data, the fingerprint, the count, and
   the documents that failed. A failed document is listed and left out of every mean.
6. **The core imports only the standard library** (`REQ-CORE-01`).
7. **Nothing private in a tracked file:** no credential, no home path, no name of a private
   repository (`REQ-QUAL-06`). The repository is public. Notes that need such things live in
   `docs/internal/`, which git ignores.
8. **Write clear technical English** in every docstring, comment, commit message and page:
   short sentences, one idea each, concrete numbers instead of adjectives. Explain a term
   where it first appears; the reader may not know the project.
9. **When a requirement is ambiguous, ask.** Do not build both readings.

## Commands

Milestone M0 creates them. Until then the only runnable files are the pattern examples:

```bash
python docs/patterns/examples/01_adapter.py
```

After M0, list here: how to install, `make test`, `make lint`, and how to run one test file.
Before finishing any piece of work, run the gate commands and report the counts they print.
