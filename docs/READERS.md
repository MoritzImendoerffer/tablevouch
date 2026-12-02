# Readers and combinations

This page lists the models that can fill the two reader roles, what is known about each, and
which combinations version 1 tests first. It is the background of `REQ-READ-03`, `REQ-READ-04`
and Gate 4 in [`REQUIREMENTS.md`](REQUIREMENTS.md).

**The facts were collected from model cards, licence files and papers on 2026-12-02.** Models
of this kind are replaced every few months. Check the source before relying on a line. Numbers
in square brackets refer to the sources at the end. "Not verified" means no primary source
was found; it does not mean "no".

## 1. Summary

- **No combination is known to be better than the reference.** The reference, PaddleOCR-VL-1.6
  with Docling's TableFormer V1 and the grid reader, is the only one with judged error rates.
  Everything else on this page is a candidate for the combination trial
  ([`EVALUATION.md`](EVALUATION.md), section 4).
- **The pixel reader is not the weak part.** PaddleOCR-VL-1.6 has one of the highest table
  scores among models under permissive licences (94.76 on OmniDocBench v1.6) [1].
- **Rank is the wrong way to choose a partner.** Two readers confirm each other only when they
  fail in different ways. The best-known pixel readers do not: PaddleOCR-VL-1.6's training
  labels were checked or replaced by the consensus of GLM-OCR, MinerU2.5-Pro and Qianfan-OCR
  [3], and MinerU2.5-Pro's labels came from the consensus of MinerU2.5, PaddleOCR-VL and a
  Qwen model; its paper says such models show "highly consistent failure patterns on the same
  set of hard samples" [11].
- **Licences remove several leaders.** The model with the highest table score is "not intended
  for use within the European Union" [34]; another needs a commercial licence above a revenue
  threshold [36]; MinerU2.5's weights are under AGPL-3.0 [7].
- **Three combinations are tested first** (section 5): the reference; the reference with a
  second pixel reader from an unrelated maker for picture tables; the reference pixel reader
  with a second PDF-text reader from another maker.

## 2. The two roles

| Role | What the model does | What can go wrong | Reference |
|---|---|---|---|
| **Pixel reader** | reads structure and text from a picture of the region | wrong characters, invented text, endless repetition, wrong structure | PaddleOCR-VL-1.6 |
| **PDF-text reader** | predicts the structure; each cell's text is copied from the PDF's words (or, on a picture, from an OCR engine's words) | wrong structure; no fault in characters that the PDF holds | Docling TableFormer V1 |

The grid reader is a third kind and needs no model.

**Reader families.** A reader declares a family, and a policy accepts a confirming reading
only from another family (`REQ-READ-11`). Readers whose training labels were built from each
other's output count as one family, whoever made them. From the sources above, PaddleOCR-VL,
MinerU2.5-Pro and GLM-OCR form one family for this purpose. The OCR engine behind a PDF-text
reader on a picture table has a family too: PP-OCR (through RapidOCR) is Baidu's, as
PaddleOCR-VL is.

## 3. Pixel readers

Scores marked (L) are from the official OmniDocBench leaderboard, version 1.6, as updated on
2026-11-26; it does not say who ran each model [1]. (V) means reported by the model's maker.
"Weights" is the size at 16-bit precision, computed from the parameter count; the GPU memory
in use is higher and was not verified for any model.

| Model | Maker, date | Licence of the weights | Size | How it runs | Table output | Table score | Notes |
|---|---|---|---|---|---|---|---|
| **PaddleOCR-VL-1.6** | Baidu, 2026-05 [2] | Apache-2.0 [2] | 0.96 B parameters, 1.9 GB | `paddleocr`, `transformers`; a vLLM-based server [2][5] | OTSL [3] | TEDS 94.76 (L) [1] | the reference. A user reports one table on which it repeats a sentence up to its token limit [6] |
| **LightOnOCR-2-1B** (successor: LightOnOCR-3-4B, 2026-10) | LightOn, 2026-01 [25][27] | Apache-2.0 [25] | 1.0 B, 2.0 GB (the successor 4.5 B, 9.1 GB) | `transformers`, `vllm serve` [25] | HTML [26] | 89.0 and 90.2 on the table part of olmOCR-Bench (V) [25][27]; no entry on OmniDocBench v1.6 | not named in the label pipelines of [3] and [11]; aimed at Latin-script PDFs; 0.50% looping answers (V) [26] |
| **OvisOCR3** | Alibaba, 2026-10 [20][21] | Apache-2.0 [20] | 0.85 B, 1.7 GB | vLLM [20] | HTML [20] | TEDS 94.99 (L) [1] | the sources of its training labels are not verified |
| **Granite Docling V2 2B** (earlier: Granite-Docling 258M) | IBM, 2026-11 [30] | Apache-2.0 [30] | 2.48 B, "about 6 GB" [30] | Docling, `transformers`, vLLM [29] | OTSL [30] | 89.8 on IBM's own test data (V) [31] | same maker as TableFormer, so a poor partner for it |
| **MiniCPM-OCR 1.0** | OpenBMB, 2026-10 [37] | Apache-2.0 [37] | 1.30 B, 2.6 GB | vLLM, SGLang, llama.cpp [37] | HTML [37] | TEDS 94.40 (L) [1] | uses a layout model by Baidu [37] |
| **TeleOCR** | China Telecom AI, 2026-08 [35] | Apache-2.0; the code repository shows no licence [35] | 1.42 B, 2.8 GB | `transformers`; vLLM not verified [35] | not verified | TEDS 96.82 (L) [1] | labels from the vote of several models [57] |
| GLM-OCR | Z.ai, 2026-01 [13] | MIT [13] | 0.9 B stated, 2.7 GB | `transformers`, vLLM, SGLang [13][14] | HTML [14] | TEDS 92.83 (L) [1] | same label family as the reference [3] |
| MinerU2.5-Pro | OpenDataLab, 2026-05 [8] | Apache-2.0 [8] | 1.16 B, 2.3 GB | `mineru-vl-utils`, vLLM [8] | OTSL [11] | TEDS 93.42 (L) [1] | same label family as the reference [11] |
| DeepSeek-OCR 2 | DeepSeek, 2026-01 [22] | Apache-2.0 [22] | 3.39 B, 6.8 GB | `transformers` with remote code; vLLM [22] | not verified | TEDS 83.89 (L) [1] | its maker reports repetition on 2.9% of PDFs [24] |
| olmOCR 2 | Allen AI, 2025-10 [32] | Apache-2.0, with a note on research and educational use [32] | 8.29 B, 16.6 GB | its own toolkit on vLLM [33] | HTML [33] | 84.9 on its own benchmark's tables (V) [32] | too large to sit beside a partner on 24 GB at full precision |

**Ruled out by licence:** MinerU2.5 (weights under AGPL-3.0) [7]; dots.ocr (MIT with an added
agreement that prohibits uses) [17]; Youtu-Parsing-Omni (not for use in the EU) [34]; OXR-1.0
(a commercial licence above USD 2 million of funding or revenue) [36]. They may exist only as
separate, optional reader packages (`REQ-QUAL-01`).

## 4. PDF-text readers

| Model | Maker, date | Licence | Size | How it runs | Output | Table score | Notes |
|---|---|---|---|---|---|---|---|
| **Docling TableFormer V1** | IBM; `docling-models` v2.3.0 [41] | code MIT [43]; weights CDLA-Permissive-2.0 and Apache-2.0, both listed [41] | a 213 MB file ("accurate" mode) | inside Docling | OTSL and one box per cell [44] | TEDS 93.6, the data set not named (V) [41] | the reference. A known open fault: a degenerate answer up to its step limit drops data rows [44] |
| **Table Transformer v1.1-All** (TATR) | Microsoft, 2023-08; the repository is archived [38] | MIT [38][39] | 28.8 M parameters, a 110 MB file | `transformers`, or the repository's script [38][39] | boxes for rows, columns, headers and spanning cells; cells by intersection; the text is supplied separately [38] | 81% exact match on a corrected ICDAR 2013 set [40] | a detector: it cannot repeat or invent text. Trained on PubTables-1M and a corrected FinTabNet only; no longer maintained [38] |
| Docling TableFormerV2 | IBM, 2026-01, a preview [42] | Apache-2.0 [42] | about 52 M, 210 MB | a Docling option [42] | OTSL and one box per cell [42] | none on its card | the origin tested it on 40 control tables and it was wrong on all 40 |
| UniTable (large) | Georgia Tech, 2024-04 [45] | MIT [45][46] | three models of about 0.5 GB [46] | its own repository; no server [45] | HTML structure, cell boxes and cell text as separate models [45] | 98.89 structure score on FinTabNet (its authors) [47] | a limit of 512 structure tokens: long tables fail [47][48] |
| SLANeXt, SLANet_plus | Baidu [49][50] | Apache-2.0 [49][50] | 351 MB and 6.9 MB files | `paddleocr`; ONNX through RapidTable [49][52] | HTML structure and cell polygons [49] | 69.65% and 63.69% on Baidu's own Chinese test set (V) [49][50] | same maker as the reference pixel reader |

RapidTable is a wrapper around the SLANet and UniTable weights, not a model of its own [52].
A release of the Table Transformer called "v1.2" appears in a paper's result table; the
repository lists v1.0 and v1.1 only [38].

## 5. The combinations to test first

A combination's GPU memory must fit one 24 GB card beside the service (`REQ-HOST-04`). All
three below do by the size of their weights; the memory in use must be measured.

| # | Combination | What it tests | Why this one |
|---|---|---|---|
| A | grid reader + TableFormer V1 + PaddleOCR-VL-1.6 | the reference | the only combination with judged error rates |
| B | A, plus **LightOnOCR** as a second pixel reader on regions without a text layer | whether two unrelated pixel readers settle picture tables: 19,582 flags in the reference run, 14,377 after change E1 of [`RULES_EVALUATION.md`](RULES_EVALUATION.md) | Apache-2.0; from a maker outside the label consensus of [3] and [11]; served by vLLM, so it runs through the generic `openai-vlm` adapter; 2 GB of weights |
| C | grid reader + **Table Transformer v1.1** + PaddleOCR-VL-1.6 | whether another PDF-text reader lifts `structure_differs`: 13,857 flags | MIT; another maker and another kind of model than both reference models; 110 MB. Its risks: unmaintained, and trained on two data sets only |

Further combinations, if B or C show a gain: OvisOCR3 as the second pixel reader (higher table
score, lineage unknown); TableFormer V1 **and** Table Transformer together, with the pixel
reader stored when either confirms it; Granite Docling V2 with Table Transformer, a
combination without any Baidu model.

**Combinations not worth the GPU time:** PaddleOCR-VL-1.6 with GLM-OCR or MinerU2.5-Pro (one
label family); with SLANeXt or SLANet_plus (one maker); Granite Docling with TableFormer (one
maker, one output format).

## 6. What an adapter needs per model

From the tables above, the generic `openai-vlm` adapter must be configurable for:

- the prompt that asks for a table;
- the output format (OTSL, HTML, Markdown), which selects the parser (`REQ-READ-05`);
- the clean-up of the model's markup (`REQ-READ-06`);
- the token limit and the guard's factor (`REQ-READ-07`, `08`). The guard matters for every
  model here: looping is reported for PaddleOCR-VL [6], DeepSeek-OCR 2 [24], LightOnOCR [26]
  and dots.ocr [17].

A PDF-text reader that returns boxes (Table Transformer) needs one more step in its adapter:
the cells are the intersections of row and column boxes, and each cell takes the PDF's words
whose centre it holds. This is the grid reader's own rule for words (`RULES.md`, section 3.2),
and the adapter must use the same function.

## 7. Limits of this page

- **Nothing here was run.** Sizes, scores and failure reports are quoted.
- **Scores are on other documents**, mostly scientific papers and Chinese and English mixed
  sets, and OmniDocBench itself has errors in its table annotations, according to an
  independent paper [56].
- **Independence is inferred from papers.** Only a judged sample shows how often two readers
  are wrong together.
- **GPU memory in use was not verified** for any model.

## 8. Sources

Read on 2026-12-02. Numbers follow the research notes; unused numbers are left out.

1. https://github.com/opendatalab/OmniDocBench/blob/main/README.md
2. https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6
3. https://arxiv.org/abs/2606.03264
5. https://www.paddleocr.ai/latest/en/version3.x/pipeline_usage/PaddleOCR-VL.html
6. https://github.com/PaddlePaddle/PaddleOCR/issues/18467
7. https://huggingface.co/opendatalab/MinerU2.5-2509-1.2B
8. https://huggingface.co/opendatalab/MinerU2.5-Pro-2605-1.2B
11. https://arxiv.org/abs/2604.04771
13. https://huggingface.co/zai-org/GLM-OCR
14. https://github.com/zai-org/GLM-OCR
17. https://huggingface.co/rednote-hilab/dots.ocr
20. https://huggingface.co/ATH-MaaS/OvisOCR3
21. https://arxiv.org/abs/2610.33066
22. https://huggingface.co/deepseek-ai/DeepSeek-OCR-2
24. https://arxiv.org/abs/2601.20552
25. https://huggingface.co/lightonai/LightOnOCR-2-1B
26. https://arxiv.org/abs/2601.14251
27. https://huggingface.co/lightonai/LightOnOCR-3-4B
29. https://huggingface.co/ibm-granite/granite-docling-258M
30. https://huggingface.co/ibm-granite/granite-docling-v2-2b
31. https://arxiv.org/abs/2611.37727
32. https://huggingface.co/allenai/olmOCR-2-7B-1025
33. https://github.com/allenai/olmocr
34. https://huggingface.co/tencent/Youtu-Parsing-Omni
35. https://huggingface.co/XingChen-AGI/TeleOCR
36. https://huggingface.co/SoMarkAI/OXR-1.0
37. https://huggingface.co/openbmb/MiniCPM-OCR-1.0
38. https://github.com/microsoft/table-transformer
39. https://huggingface.co/microsoft/table-transformer-structure-recognition-v1.1-all
40. https://arxiv.org/abs/2303.00716
41. https://huggingface.co/docling-project/docling-models
42. https://huggingface.co/docling-project/TableFormerV2
43. https://github.com/docling-project/docling-ibm-models
44. https://github.com/docling-project/docling/issues/4255
45. https://github.com/poloclub/unitable
46. https://huggingface.co/poloclub/UniTable
47. https://arxiv.org/abs/2403.04822
48. https://github.com/poloclub/unitable/issues/2
49. https://huggingface.co/PaddlePaddle/SLANeXt_wired
50. https://huggingface.co/PaddlePaddle/SLANet_plus
52. https://github.com/RapidAI/RapidTable
56. https://arxiv.org/abs/2605.07492
57. https://arxiv.org/abs/2608.12898
