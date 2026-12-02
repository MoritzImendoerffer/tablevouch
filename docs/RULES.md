# The rules

This page states the rules that version 1 must implement as its **reference policy**. They are
the rules that were tested on documents of the European Medicines Agency (EMA) in November
2026, written here without the names of the two models they were tested with. Whether they can
be improved is the subject of [`RULES_EVALUATION.md`](RULES_EVALUATION.md).

Words such as *region*, *reading* and *route* are explained in [`GLOSSARY.md`](GLOSSARY.md).

## 1. The routes

Each table region takes the first route that fits. The order is fixed.

| Order | Route | When | What is stored |
|---|---|---|---|
| 1 | `text` | the region is not a table: the grid reader took a frame of one cell, or the text layer in the box holds 5 or more runs of 4 or more dots (a list of contents) | no table; the region stays text |
| 2 | `grid` | the grid reader takes the region | the grid reader's cells |
| 3 | `flagged`, reason `answer_cut` | the pixel reader's answer is empty or reached its bound (section 4) | the pixel reader's cells; the PDF-text reader's when the pixel reader gave none |
| 4 | `flagged`, reason `no_second_reading` | the box holds no character of the text layer, or the PDF-text reader returns at most one cell with text | the pixel reader's cells |
| 5 | `flagged`, reason `structure_differs` | the two readings do not have text in the same places (section 2) | the pixel reader's cells |
| 6 | `flagged`, reason `grid_differs` | the two readings have the same cells, but they contradict a grid that the grid reader found and declined (section 3.3) | the pixel reader's cells |
| 7 | `agree` | the two readings have the same cells | the pixel reader's cells |
| 8 | `repaired` | the same places, some characters differ, and the repair settles every differing cell (section 5) | the pixel reader's cells with the repaired characters |
| 9 | `flagged`, reason `repair_trap`, `cell_not_settled` or `too_many_patches` | the repair does not settle the region | the pixel reader's cells |

Why the pixel reader's cells are stored on `agree`: its markup carries what the text layer
loses, such as a raised footnote mark. On `agree` the characters are confirmed by the text
layer anyway.

**In terms of evidence.** Routes 3 to 9 need two readings: a *primary* reading and a
*confirming* reading from another reader family. In the reference policy the primary reading
has `text_from = pixels` and the confirming reading has `text_from = pdf_text`. Rule 4 is the
statement "there is no confirming reading whose text comes from the PDF". The policy names
kinds of evidence, so any pair of readers that supplies them can run under it.

## 2. "The same cells"

Two readings are compared as follows.

- Only cells with text count.
- A cell's place is its rank among the rows that hold text and its rank among the columns that
  hold text. An empty row or column therefore changes nothing.
- Before two texts are compared, they are normalised: markup, bullet variants, white space and
  typographic variants (curly quotes, dash variants, Unicode compatibility forms) are removed.
  The markup to remove is part of each reader's adapter (requirement `REQ-READ-06`), because
  each model writes its own.
- *The same places*: both readings have text at exactly the same set of places.
- *The same cells*: the same places, and equal normalised text at each place.

## 3. The grid reader

The grid reader uses no model. Where the PDF draws a full grid around the cells of a table,
the grid gives the cells and the text layer gives the text. Two neighbouring grid positions
with no rule drawn between them are one merged cell.

### 3.1 When it declines

It declines a region for the first of these reasons, and records every reason that applies.

| # | Reason | The region is declined when |
|---|---|---|
| 1 | `no grid` | fewer than two vertical or two horizontal rules cover half of the box |
| 2 | `word outside`, `word across rule` | a word of the box lies outside the grid, or a drawn rule crosses a word |
| 3 | `merged cell` | a merged cell holds text |
| 4 | `broken rule`, `marks unreadable` | short marks inside the box line up to a rule that does not cross half of it (a dotted rule, a rule under some columns only); or the marks cannot be read, so this check cannot run |
| 5 | `slanted text` | a word that is not set at a multiple of 90 degrees meets the box (a diagonal watermark, a turned header) |
| 6 | `no words` | the grid holds no word of the text layer (a picture) |
| 7 | `gap columns` | inside one cell, two or more lines have a wide gap at the same place: white space sets apart columns that no rule divides |
| 8 | `stacked rows` | in one grid row, two or more cells hold the same number (2 or more) of short lines: white space sets apart rows that no rule divides |
| 9 | `one column` | the grid has one column and two or more rows |

Rules 6 to 8 run only on a region that rules 1 to 5 take, and rule 9 only on one that rules 1
to 8 take. One exception: rules 6 to 8 also run on a frame of one cell whose only reason so
far is `slanted text`, so that a framed note on a page with a watermark can still be text.

### 3.2 How it reads a taken grid

- **Words into cells.** A word belongs to the cell that holds its centre.
- **Lines.** The words of a cell are read in lines, top to bottom, each line left to right. A
  word joins the current line when its vertical extent overlaps the line's by more than 0.25
  of the smaller of the two heights.
- **Empty bands.** A grid row is left out when no cell with text covers it and no inner
  vertical rule covers half of its height. An empty row that column rules cross stays. Empty
  columns stay.

### 3.3 A declined grid still counts as evidence

Two models can agree on a wrong structure. Where the grid reader found a grid and declined it,
the agreed table is compared with that grid. The region is flagged `grid_differs` when

- the table has fewer columns than the drawn rules cut the box into, or
- the table has as many columns as the grid, and one of its cells covers two drawn cells.

More columns than drawn ones is no fault: white space can set apart columns that no rule
divides.

### 3.4 Thresholds

All lengths are in points (1/72 inch).

| Name | Value | Meaning |
|---|---|---|
| `RULE_THIN` | 1.0 | a drawn line thinner than this is a rule |
| `THIN_BOX` | 2.5 | a filled box thinner than this is a rule |
| `RULE_MIN` | 4.0 | a rule is longer than this |
| `SEARCH` | 4.0 | rules are searched this far beyond the box |
| `CLUSTER` | 2.5 | rule positions within this distance are one rule |
| `HALF` | 0.5 | a rule counts when it covers this share of the box; a cell boundary when this share of the cell's side |
| `WORD_MARGIN` | 2.0 | a word belongs to the box when its centre lies within this distance of it |
| `ACROSS_X`, `ACROSS_Y` | 1.0, 0.3 | a vertical rule crosses a word when it lies more than 1.0 inside it; a horizontal rule when more than 0.3 of the word's height |
| `MARK_MIN`, `MARK_STRAIGHT` | 0.2, 1.0 | a mark is longer than 0.2; its points lie within 1.0 of one line |
| `STRAY_EDGE`, `STRAY_ACCEPTED` | 3.0, 3.0 | marks closer than this to the box's edge are not checked; marks within this distance of a rule of the grid belong to it |
| `STRAY_SHARE`, `STRAY_COUNT` | 0.05, 5 | marks that cover this share of the box, or number this many, make a broken rule |
| `SLANT` | 0.05 | a direction is slanted when both its components exceed this share of its length |
| `GAP_MIN`, `GAP_FACTOR` | 12.0, 2.5 | a gap between words is wide above the larger of 12.0 and 2.5 times the median gap |
| `GAP_OVERLAP` | 2.0 | two wide gaps of one cell stand at the same place when they overlap by more than this |
| `SHORT_LINE` | 0.6 | a short line spans at most this share of its cell's width |
| `LINE_OVERLAP` | 0.25 | section 3.2, lines |

## 4. The guard of a pixel reader

A generative model can repeat a row until it reaches its token limit. The guard bounds the
answer by the text the region can hold.

- **The bound.** `min(limit, ceil(factor × characters + slack))` tokens, where *characters* are
  those of every text cell (text layer and OCR) whose centre lies in the box. When the box
  holds no character, the bound is the model's limit. Reference values, measured on 4,383
  answers of PaddleOCR-VL: `factor` 1.09, `slack` 256, `limit` 8,192. The factor is a property
  of a model's tokeniser and must be measured again for another model (`REQ-READ-08`).
- **The cut.** An answer that reaches its bound has its trailing repetition cut to one copy,
  with the copy's rows kept whole. A repetition is a tail that repeats at least 3 times, with a
  period of at most 2,000 characters, over at least 200 characters.
- **The status.** A reading that reached its bound has the status `cut`, and rule 3 of section
  1 flags its region.

## 5. The repair

The repair runs when two readings have text in the same places and some cells differ. For each
differing cell, the two normalised texts are aligned character by character.

- A differing block of at most 3 characters on both sides is patched: the pixel reader's
  characters are replaced by the text layer's. Its markup and spacing elsewhere stay.
  Example: "1,0 mol/mL" becomes "1,0 mmol/mL".
- A longer block is text that moved, was cut or was added: reason `cell_not_settled`.
- A patch beside markup, or a patch that would delete a character between two words where the
  text layer has a space, is a trap: reason `repair_trap`.
- Patches that would replace more than 5% of the region's characters are not applied: reason
  `too_many_patches`. A text layer with a broken character map would otherwise overwrite a
  right reading.

The reasons are tested in this order: `repair_trap`, `cell_not_settled`, `too_many_patches`.
The repair copies characters only from a reading with `text_from = pdf_text`.

## 6. Rules around the readers

- **OCR of table regions.** A region whose box holds at least one character of the text layer
  is not sent to OCR. The count is taken after the watermark filter.
- **The watermark filter.** Words of a diagonal watermark that repeats over pages are taken out
  of the page's words before any reader sees them, and the count of removed words is recorded
  per region.

## 7. How a rule changes

1. A change of any rule or threshold gets a new policy version, and therefore a new
   fingerprint.
2. The change is first counted by **replay** on stored readings: how many regions change their
   route, and which.
3. A change that moves regions *off* a flag needs a **judged sample** of the moved regions
   before it is used: at least 60 regions, drawn with a recorded seed, from documents that the
   rule was not shaped on.
4. A change that only moves regions *onto* a flag needs no sample; it costs later checks.
5. Error rates are published per policy version and combination, never carried over.
