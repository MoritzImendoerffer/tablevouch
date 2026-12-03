# Glossary

The words this project uses, in the order a new reader needs them.

| Term | Meaning |
|---|---|
| **The origin** | The private project in which the rules were built and tested: a conversion of about 66,000 PDFs of the European Medicines Agency into text and tables, in November and December 2026. Its code and its stored results are not public; its measurements are quoted here. |
| **Text layer** | The text a PDF holds behind what it shows: what you get when you copy text from a page. A scanned page has none, unless an OCR tool added one. |
| **Drawn rules** | The straight lines a PDF draws as vector graphics. In a ruled table they form the grid of its cells. "Rule" in this sense is a typographic word for a line. |
| **Table region** | One table on one page: the page number and a box. A table that runs over three pages is three regions. Older notes of the project call a region a "part". |
| **Reader** | Anything that turns a table region into cells. A reader may be a program without a model (the grid reader) or a model behind an adapter. |
| **Reading** | One reader's result for one region: its cells, its status, and where its structure and its text come from. |
| **Grid reader** | The reader without a model. It takes the cells from the drawn rules and the text from the text layer. It declines a region when the rules do not form a simple, complete grid. |
| **Pixel reader** | A model that reads structure and text from a picture of the region. Its characters can be wrong, and it can invent text. |
| **PDF-text reader** | A model that predicts only the structure of a table and copies each cell's text from the text layer. Its characters are the PDF's own; its structure can be wrong. |
| **Declined** | A reader's answer "I will not read this region", with a reason. Declining is a result, not an error. |
| **Route** | Which reading was stored for a region, and on what grounds: `text`, `grid`, `agree`, `repaired` or `flagged`. |
| **Basis** | The evidence behind a route, recorded beside it: which reader confirmed the structure, and where the characters come from. |
| **Flag** | The mark on a region whose stored reading cannot be trusted without a look. A flag always carries a reason, such as `structure_differs`. |
| **Later check** | Whatever looks at flagged tables afterwards: a person, or a stronger model. It is outside version 1. |
| **Route policy** | The ordered rules that turn the readings of a region into a route. A policy has a name and a version. |
| **Combination** | A set of readers together with a route policy. Error rates belong to a combination. |
| **Fingerprint** | Eight hex characters computed from everything that can change a result: rule thresholds, policy version, reader names, model revisions. Every record carries it. |
| **Replay** | Computing the routes again from stored readings, without running a model. It makes a new policy or a new combination cheap to test. |
| **Judged sample** | Tables drawn with a recorded random seed and compared with their page pictures by a person or a model, under a written rubric: right, minor, wrong. |
| **Error rate of a route** | The share of judged tables on that route that are wrong, with its sample size and an upper confidence bound. |
| **Catch rate of the flag** | Of all wrong tables, the share that carry a flag. Its counterpart is the share of flagged tables that are in fact right, which is the cost of the later check. |
| **Batch** | One or more PDFs submitted together to the service. It is quoted before it starts, and it has its own progress, cost and optional cap. A single PDF is a batch of one. |
| **Worker** | A container on a machine with a GPU that takes documents from the service, parses them, returns the files, and exits when there is no work. Not to be confused with a parse process: one worker runs one or more. |
| **Quote** | The estimate shown before a batch starts: the pages to parse, the GPU hours, and the money, with the rate and price it used. |
| **Spend estimate** | The money spent as the service computes it: each worker's machine time times the price per hour it reports. The provider's bill is the real number and arrives hours later. |
| **Cap** | A limit on the spend estimate, per month or per batch. At a cap no new document starts; running ones finish. |
| **Spot machine** | A cloud machine sold at a discount that the provider can take back at short notice (30 seconds to 2 minutes). |
| **TEDS** | Tree-edit-distance-based similarity: a standard score between 0 and 1 that compares a table with a reference table as HTML trees. |
| **OTSL** | A compact markup for table structure that Docling and several models use. |
