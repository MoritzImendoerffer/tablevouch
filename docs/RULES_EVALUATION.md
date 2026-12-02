# Evaluation of the current rules

**Date:** 2026-12-02. **Kind:** a desk evaluation on stored records. No model was run, no rule
was changed, and no new table was judged.

## Summary

- **The rules do what they claim on the documents they were tested on.** On two judged tests,
  tables without a flag were wrong in 4 of 120 on route `grid`, 4 of 120 on `agree` and 2 of 62
  on `repaired`.
- **The rules flag too much, and most of it is avoidable.** In a run of 1,500 PDFs, 38,548 of
  89,991 table regions (42.8%) were flagged. Half of all judged flagged tables were right.
- **The largest group of flags has a second reading that the rules ignore.** 19,582 flagged
  regions are tables set as pictures. For 5,205 of them a second reader already returned
  exactly the same cells; the rule does not count it because its text comes from OCR.
- **The grid reader gives up on merged cells.** 12,463 regions have a drawn grid that the
  reader declines first for a merged cell that holds text, 8,244 of them for that reason alone.
  They then cost 7.4 seconds each in the pixel reader, and 6,709 of them end with a flag.
- **Where two models differ, a third opinion exists and is unused.** In 5,043 regions flagged
  `structure_differs`, the PDF draws a grid that could say which model is right.
- **The rules name two models.** The guard's constants, the markup clean-up and the function
  signatures are written for PaddleOCR-VL and TableFormer. Stated as kinds of evidence, the
  same rules run with any pair of readers.
- **One reader takes 85% of the time.** The pixel reader used 112 of 132 worker-hours. Every
  region that a cheaper check settles saves 7.4 seconds.
- **Seven changes are proposed, ranked, each with the count of regions it touches and the test
  it needs** (section 5). Four need no GPU. None is adopted here: under the project's own rule,
  a change that removes flags needs a judged sample first.

## 1. The evidence

| Source | What it is |
|---|---|
| First judged test, 2026-11-30 | 270 PDFs that no rule had seen; 238 regions judged by model judges, 40 of them also by the owner (37 judged right by the owner; the judges differed on 5, each time stricter) |
| Second judged test, 2026-11-30 | 44 further PDFs, 2 from each of 22 document types, after the rules were tightened once; 184 regions judged, 20 also by the owner (agreement on 19) |
| Reference run, 2026-11-30 to 12-02 | 1,500 PDFs, 124,052 pages, 89,991 table regions, one fixed setup (grid reader, TableFormer V1, PaddleOCR-VL-1.6). The list starts with the documents whose tables are most complex, so it is harder than the corpus average |
| Counts for this page | one read-only script over the stored records of the reference run (`rules_eval.py`, kept with those records) |

All documents are public documents of the European Medicines Agency: assessment reports, risk
management plans, procedural tables, safety reports. Nearly all are exported from Word.
Nothing here says how the rules behave on other kinds of PDF.

## 2. What the judged tests say

| Route | First test: wrong of judged | Second test | Both | Upper bound (95%, one-sided) |
|---|---|---|---|---|
| `grid` | 2 of 60 | 2 of 60 | 4 of 120 | 7.5% |
| `agree` | 3 of 60 | 1 of 60 | 4 of 120 | 7.5% |
| `repaired` | 0 of 28 | 2 of 34 | 2 of 62 | 9.8% |
| `text` (a table after all) | 6 of 30 | 0 of 30 | rule changed between the tests | |
| `flagged` | 30 of 60 | not judged | | |

The rules changed once between the tests, so the two columns are not the same measurement.

**The flagged tables, by reason** (first test):

| Reason | Judged | Wrong | Right or minor |
|---|---|---|---|
| `structure_differs` | 23 | 15 | 8 |
| `no_second_reading` | 18 | 5 | 13 |
| `cell_not_settled` | 10 | 4 | 6 |
| `repair_trap` | 9 | 6 | 3 |

Two things follow. A flag for `structure_differs` is earned: the stored table is wrong in 15
of 23. A flag for `no_second_reading` mostly marks good tables: 13 of 18 are right, and they
are flagged only because nothing confirmed them.

**Every fault found on a route without a flag** (10 over both tests):

| Route | Fault | Cause |
|---|---|---|
| `grid` | a raised footnote mark moved to the front of its cell | word order inside a cell; changed after the first test |
| `grid` | a table without column lines stored as one column | changed after the first test (rule 9) |
| `grid` | 10 rows stored as 1 | the row lines are drawn as rows of tiny pictures, which the reader does not see |
| `grid` | "<200 cells/mm³" stored as "<200 3 cells/mm" | a raised character sits above its line; words joined by the PDF library |
| `agree` | an empty middle column dropped by both models | changed after the first test (`grid_differs`) |
| `agree` | two cells joined across a drawn row line by both models | changed after the first test (`grid_differs`) |
| `agree` | a header band stored as two cells instead of one spanning cell | both models agree on it |
| `agree` | an asterisk that the page does not show | a diagonal watermark crosses the cell; both models read it |
| `repaired` | "ed" added to a cell | part of a diagonal watermark |
| `repaired` | one cell with three paragraphs stored as three rows | both models split it |

## 3. Where the regions go

Reference run, 89,991 regions:

| Step | Regions | Share |
|---|---|---|
| Grid reader takes the region | 33,855 (33,745 `grid`, 110 `text`) | 37.6% |
| Grid reader declines; route `text` by the dots rule or a frame | 1,810 | 2.0% |
| Both models read it, `agree` | 13,606 | 15.1% |
| Both models read it, `repaired` | 2,172 | 2.4% |
| Flagged | 38,548 | 42.8% |

**Why the grid reader declines** (56,136 regions, by the first reason), and how many of them
end with a flag:

| First reason | Regions | Of these flagged |
|---|---|---|
| `no grid` | 32,666 | 26,426 (19,585 of them `no_second_reading`) |
| `merged cell` | 12,463 | 6,709 |
| `word outside` | 3,938 | 1,979 |
| `broken rule` | 2,210 | 1,168 |
| `gap columns` | 1,958 | 899 |
| `stacked rows` | 1,520 | 504 |
| `slanted text` | 972 | 548 |
| `word across rule` | 303 | 244 |
| `one column` | 58 | 23 |
| `no words` | 48 | 48 |

**Why regions are flagged** (38,548):

| Reason | Regions | Share of flags |
|---|---|---|
| `no_second_reading` | 19,815 (19,582 without any text layer in the box; 233 where the PDF-text reader returned one cell or none) | 51.4% |
| `structure_differs` | 13,857 | 35.9% |
| `cell_not_settled` | 2,321 | 6.0% |
| `repair_trap` | 1,963 | 5.1% |
| `grid_differs` | 396 | 1.0% |
| `answer_cut` | 181 | 0.5% |
| `too_many_patches` | 15 | 0.04% |

**Time.** The pixel reader read 54,326 regions in 112.0 worker-hours, 7.4 seconds per region.
The whole run took 131.9 worker-hours. The PDF-text reader needs under a second per call.

## 4. Findings

### 4.1 Picture tables have a second reading that is not counted

A table set as a picture has no text layer in its box. The rule then says
`no_second_reading`. But the PDF-text reader did read these regions: an OCR engine supplied
the words, and the reader put them into its cells. Compared with the pixel reader's table
(19,582 regions):

| The two readings have | Regions | Share |
|---|---|---|
| the same cells | 5,205 | 26.6% |
| the same places, other characters | 5,122 | 26.2% |
| the same counts of rows and columns, text in other places | 4,056 | 20.7% |
| other rows or columns | 5,112 | 26.1% |
| no text from the PDF-text reader | 87 | 0.4% |

So 5,205 flags (13.5% of all flags) are on tables that two readers, one with OCR text and one
reading pixels, read identically, cell by cell. The first test found 13 of 18 tables flagged
for `no_second_reading` to be right, which fits.

**The caveat.** Agreement only counts when the two readers fail in different ways. Here the
OCR engine (PP-OCR, through RapidOCR) and the pixel reader (PaddleOCR-VL) come from the same
maker. They are different models, but they may share training data, and nothing measured says
how often they are wrong together. This is why the change needs a judged sample and its own
basis in the record (`characters: ocr`), with its own error rate.

### 4.2 The grid reader declines every merged cell with text

Rule 3 of the grid reader exists because a missing line cannot be told from a merged cell: if
a PDF does not draw the line between two cells, the reader would join their texts. The rule is
safe and expensive. 12,463 regions are declined first for it. They hold a drawn grid, which is
the strongest evidence for structure there is, and the rules then ignore it except for the
narrow `grid_differs` test.

Two uses of a grid with merged cells need no new model:

- **As a confirming reading.** If the grid's cells, read with their merges, equal the
  PDF-text reader's cells, two independent sources agree on the structure (drawn lines and a
  model), and every character is the PDF's own. The region needs no pixel reader.
- **As an arbiter.** Of the 12,463 regions, 5,043 are flagged `structure_differs`: the two
  models disagree. The grid with merges can be compared with each model's table. If it equals
  one of them, two of three independent readings agree.

How often either holds is unknown: the declined grid's cells were not stored. Computing them
again needs the PDFs and a CPU.

### 4.3 What the disagreements are made of

`structure_differs`, 13,857 regions, comparing the rows and columns that hold text:

| The two tables differ in | Regions | Share | Both hold the same words |
|---|---|---|---|
| the number of rows only | 6,412 | 46.3% | 1,092 |
| nothing countable: same numbers of rows and columns, text in other places | 4,822 | 34.8% | 848 |
| the number of columns only | 1,632 | 11.8% | 260 |
| both | 991 | 7.2% | 98 |

In the 6,412 regions that differ in rows only, the pixel reader has more rows than the
PDF-text reader in 4,876 (by one row in 2,445) and fewer in 1,536. The usual picture is a cell
with several lines that one reader keeps as one row and the other splits. The stored table is
the pixel reader's, and in the first test it was wrong in 15 of the 23 judged regions flagged
`structure_differs`. So on a disagreement the stored reading is wrong more often than right, and
a third reading is what this group needs (4.2, and a second pixel reader or a stronger
PDF-text reader, [`READERS.md`](READERS.md)).

Only 2,298 regions (16.6%) hold the same words in both tables. A looser comparison that
forgives row splits would therefore settle few regions, and it would hide real faults. It is
not proposed.

### 4.4 Tables under a watermark

Both cases of invented text on unflagged routes in the second test sat where a diagonal
watermark crosses the table. The watermark filter removes the watermark's words from the text
layer, but the pixel reader still sees the watermark in the picture. In the reference run, 729
unflagged regions (504 `agree`, 225 `repaired`) lie in boxes from which watermark words were
removed, in 44 PDFs. That is 0.8% of all regions.

### 4.5 A text layer that is itself OCR output

Some PDFs are scans to which a tool added a text layer (for example Adobe's ClearScan). The
page looks right, the text holds the tool's errors, and the rules treat it as the PDF's own
text: "471152531" was stored where the page shows 47162531, on route `grid`. 48 of the 1,500
PDFs name such a tool in their metadata (9,815 pages, 7.9%). The rules have no notion of how
far a text layer can be trusted. `text_from = pdf_text` is taken as exact.

### 4.6 The rules are written for two models

| Where | What is model-specific |
|---|---|
| The route function | its arguments are named after PaddleOCR-VL and TableFormer, and it stores "PaddleOCR-VL's" table |
| The guard | the factor 1.09 was measured on PaddleOCR-VL's tokens per character; the limit 8,192 is that model's |
| The comparison | the markup that is stripped before comparing is PaddleOCR-VL's LaTeX and line-break notation |
| The repair | it maps characters around PaddleOCR-VL's markup |
| The record | reader names are fixed strings |

None of this is wrong. It means a second pixel reader cannot be tried without editing the
rules. The fix is structural and changes no decision: each of these moves into the reader's
adapter or becomes a role ([`REQUIREMENTS.md`](REQUIREMENTS.md), `REQ-READ-*`, `REQ-POL-*`).

### 4.7 Text the pixel reader invents

In the reference run the pixel reader wrote 102 Chinese characters into table cells that the
PDFs do not hold ("思想政治" inside a Hungarian address), and a raised "2" before "E14". All of
these regions were flagged for other reasons. A direct check is cheap: a character from a
script that the document's text layer never uses is evidence of invention.

### 4.8 Thresholds are absolute lengths

The grid reader's thresholds are in points and were set on A4 documents with body text of 8 to
11 points. A rule 2.5 points thick, or a word gap of 12 points, means something else on a
slide or a poster. No measurement says the thresholds are wrong; none says they transfer.

### 4.9 Known faults that no rule catches

Raised characters in grid cells, row lines drawn as pictures, and words that the PDF library
joins across a narrow gap. Each was counted in the test sets and found rare (one region of
4,936 for picture lines; about 0.025 joined words per 1,000). They stay documented limits.

## 5. Proposed changes, ranked

Each is a new policy version. "Replay" means the routes are computed again from stored
readings without a model. Regions are counts in the reference run; they say how much is at
stake, not how much will be gained.

| # | Change | Regions touched | GPU | Test before use |
|---|---|---|---|---|
| E1 | **Count an OCR-text reading as confirming** for a picture table, when both readings have the same cells. Record the basis `characters: ocr` | 5,205 flags could be lifted | none (replay) | judged sample of 60 of these regions; also count how often the two share a fault on the judged tests |
| E2 | **Read grids with merged cells and use them as evidence**: (a) settle a region when the grid with merges equals the PDF-text reader's cells; (b) lift `structure_differs` when the grid equals one model's table | up to 12,463 for (a); 5,043 flags for (b) | none (the grid reader runs on a CPU) | replay with the grid computed again; judged sample of 60 for (a) and 60 for (b) |
| E3 | **Flag a model-read table whose box held watermark words** (`watermark_in_box`) | 729 regions gain a flag | none (replay) | none needed: it only adds flags |
| E4 | **Take the model's name out of the rules**: roles, adapters, per-reader guard and markup | 0: no decision may change | none | replay must give identical routes for every region (Gate 1) |
| E5 | **A second pixel reader for picture tables** that E1 does not settle, from another maker | up to 14,377 flags | yes | the combination trial of [`EVALUATION.md`](EVALUATION.md) |
| E6 | **A stronger PDF-text reader**, tried against the current one on `structure_differs` | 13,857 flags | yes | the combination trial |
| E7 | **Trust levels for the text layer**: a page source reports `native`, `ocr` or `none`; an `ocr` layer makes `text_from = ocr`, with its own basis. And the **foreign-script check** of 4.7 as a flag reason | 48 PDFs; 102 characters | none | replay; a sample of the affected regions |

**Order.** E4 first, because it changes nothing and makes the others possible. Then E3 (free),
E1 and E2 (no GPU, largest counts). E5 and E6 need the adapters and GPU time, and their size
depends on what E1 and E2 leave. E7 needs the page source to detect an OCR layer.

**What is not proposed.** Loosening "the same cells" (4.3). Storing the PDF-text reader's
table on a disagreement: on 31 judged regions that the grid reader declines, an earlier
evaluation found the PDF-text reader's table wrong in 13 and the pixel reader's in 9.
Changing any threshold of the grid reader (no fault traces to one).

## 6. Limits of this evaluation

- **No new table was judged.** Every count of "could be lifted" is the size of a group, not a
  measured gain. The share of right tables in each group is unknown until a sample is judged.
- **One kind of document.** All numbers come from EMA documents, and the reference run starts
  with the hardest of them.
- **The first test's flagged tables are 60.** The split by reason rests on 9 to 23 tables each.
- **The declined grids were not stored**, so E2's size is an upper limit.
