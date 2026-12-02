# Evaluation

This page says how the library's claims are measured: which numbers are reported, on which
data, and how a new combination of readers or a new rule is compared with the reference. The
requirements are `REQ-EVAL-*` in [`REQUIREMENTS.md`](REQUIREMENTS.md); the gates are in its
section 5.

## 1. What is claimed, and what therefore must be measured

The library does not claim to read every table right. It claims three things:

1. **Tables without a flag are right at a stated rate.**
2. **The flag catches most wrong tables.**
3. **The price of this is known:** how many tables are flagged, and how many of those were
   right after all.

One total score cannot show any of the three. Every report therefore has these parts:

| Number | Definition |
|---|---|
| Score per route | the mean score of the tables on each route, with the number of tables |
| Share without a flag | tables on `grid`, `agree` and `repaired`, of all tables |
| Catch rate | of the tables that are wrong, the share that carry a flag |
| False flags | of the flagged tables, the share that are right |
| Each reader alone | the same score for each reader's own reading of the same regions |
| Failures | documents that failed, listed, and left out of every mean |

"Wrong" needs a definition per data set: on a benchmark, a score below a threshold that is
fixed before the run; on a judged sample, the verdict `wrong`.

## 2. Two kinds of measurement

### 2.1 A benchmark with reference tables

A benchmark gives, for each table, the table as its authors marked it. The kit compares the
stored table with it and computes the benchmark's own score. Fast and repeatable, but the
reference tables have their own faults and conventions, and public benchmarks may be part of a
model's training data.

### 2.2 A judged sample

Tables are drawn with a recorded random seed and compared with the picture of the page, by a
person or by a model, under a written rubric:

- **right:** the cells and the text match the picture;
- **minor:** the cells are right and at most two cells differ by single characters, none of
  them a digit, a unit or an identifier;
- **wrong:** every other case.

A judge sees the picture, the stored cells and the words of the text layer. A judge never sees
the route or the flag. The result is the share of wrong tables per route, with a one-sided 95%
Clopper-Pearson upper bound. With 0 wrong of 60 the bound is 4.9%; with 1 of 60, 7.7%; with 4
of 120, 7.5%.

A judged sample is the only way to measure documents without reference tables, and the only
measurement a change that removes flags is allowed to rest on
([`RULES.md`](RULES.md), section 7).

**Model judges need a person beside them.** In the origin's tests the owner judged 40 and 20
tables that model judges had judged too. They agreed on 35 of 40 and 19 of 20, and the judges
were the stricter side each time. A new kind of document needs this comparison again.

## 3. The data sets

| Data set | What it holds | Role | Notes |
|---|---|---|---|
| The origin's judged tests | 314 EMA PDFs, 6,733 tables, 422 judged regions with verdict files | the published error rates of the reference combination; Gates 1 and 2 use the 44 PDFs of the second test, the only ones stored under the final settings so far | public documents; the stored files are with the origin, a private project ([glossary](GLOSSARY.md)) |
| The reference run | 1,500 EMA PDFs, 89,991 regions, all readings stored | replay of candidate policies; drawing judged samples | starts with the documents whose tables are most complex |
| Table-BRGM | 256 pages of French geological reports made with Word, with HTML reference tables | Gate 3 | part of a benchmark that scores 15 tools from PDF to table; none passes 90% on its F1 score over TEDS [1][2] |
| ICDAR 2013 table competition | natively digital PDFs of EU and US government reports with marked tables; sources give 67 documents and about 150 tables | Gate 3 | small, old, and close to the origin's kind of document [3][4] |
| Table-arXiv | about 37,000 samples from arXiv papers | later | same benchmark as Table-BRGM [1] |
| FinTabNet, PubTables-1M | large sets from annual reports and medical papers | not for a headline number | the reference PDF-text reader and Table Transformer were trained on them |

**Rules for outside data.** The rules and thresholds are frozen before the first run on an
outside benchmark. Nothing is tuned on a benchmark that scores the library. A result on data
that a reader was trained on is labelled so.

## 4. The combination trial

A **combination** is a set of readers with a route policy, in one configuration file. The
trial compares combinations on the same regions.

1. **Choose the regions**: a benchmark, or stored results.
2. **Read once.** Each reader that any combination names reads each region once. The cache
   keeps the readings (`REQ-READ-09`). A reader that was added later is run alone
   (`read-more`).
3. **Replay each combination's policy** over the cached readings. No model runs.
4. **Report** the numbers of section 1 per combination, side by side, and the regions on which
   two combinations decide differently.
5. **Judge a sample** of the regions that a new combination moves off a flag, before anything
   is said about its error rate.

Because step 3 costs seconds, the number of combinations is limited only by step 2. Three
pixel readers and two PDF-text readers give six pairs for the reading time of five readers.

**What a new combination must show** to replace the reference as the default:

- on the outside benchmark, a higher share without a flag at a score of the unflagged tables
  that is not lower; and
- on a judged sample of at least 60 regions per route from documents no rule was shaped on, an
  error bound per route that is not higher than the reference's; and
- no dependency that breaks `REQ-QUAL-01`, and a GPU memory need that fits `REQ-HOST-04`.

## 5. What the gates measure

| Gate | Data | Passes when |
|---|---|---|
| 1 | the second judged test and the reference run, stored readings (90,538 regions) | every region has the stored route and flag; the grid reader gives the stored status and reasons |
| 2 | 20 PDFs of the second judged test, drawn with a seed | the pipeline stores the same cells and records |
| 3 | Table-BRGM, ICDAR 2013 | the report exists and the owner's pass marks, set beforehand, hold |
| 4 | the same outside data, three combinations | one comparison table exists |

A gate that does not pass is a result. It is written down with its numbers, and the owner
decides what follows.

## 6. Sources

Read on 2026-12-02 through a web search; the benchmarks themselves were not downloaded.

1. https://arxiv.org/pdf/2511.16134 (Soric and others, *Benchmarking Table Extraction from Heterogeneous Scientific PDF Documents*)
2. https://soricm.github.io/table-extraction-benchmark/
3. https://arxiv.org/pdf/2005.00589 (a paper that uses the ICDAR 2013 set and describes it)
4. https://service.tib.eu/ldmservice/dataset/bibtex/icdar-2013-table-competition
