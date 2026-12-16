# DocuGraph SDK

Turn PDFs into document-layout training data — and get it into COCO, PyTorch or Hugging Face in one line.

[![PyPI](https://img.shields.io/pypi/v/docugraph-sdk.svg)](https://pypi.org/project/docugraph-sdk/)
[![Python](https://img.shields.io/pypi/pyversions/docugraph-sdk.svg)](https://pypi.org/project/docugraph-sdk/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![CI](https://github.com/aiasset-management/docugraph-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/aiasset-management/docugraph-sdk/actions/workflows/ci.yml)
[![Downloads](https://img.shields.io/pypi/dm/docugraph-sdk.svg)](https://pypi.org/project/docugraph-sdk/)

## See it on a real page

DocuGraph finds every region on a PDF page, labels it, and keeps the text inside it.
This is one page from the sample in [`samples/`](samples/), exactly as the model labelled it:

![A paper page with DocuGraph layout boxes: page headers, section header, body text and two code blocks](docs/screenshots/sample-page-with-boxes.png)

The same page in the COCO file. Boxes are `[x, y, width, height]` in pixels of the
page image, and every box carries its text:

```json
{"id": 2, "file_name": "images/snapl15_p309_22_wadler_p002.png", "width": 1241, "height": 1754}

{"id": 17, "image_id": 2, "category_id": 7,  "bbox": [222.88, 128.8, 251.27, 20.92], "area": 5256.71,  "iscrowd": 0, "text": "A Complement to Blame"}
{"id": 21, "image_id": 2, "category_id": 10, "bbox": [225.3, 376.02, 379.93, 29.69], "area": 11278.36, "iscrowd": 0, "text": "Blame calculus in a nutshell"}
{"id": 24, "image_id": 2, "category_id": 12, "bbox": [253.52, 790.11, 262.47, 20.77], "area": 5452.37, "iscrowd": 0, "text": "Here is an untyped program."}
```

Category 7 is `page_header`, 10 is `section_header` and 12 is `text`; the full list is in
[`samples/categories.json`](samples/categories.json). The sample holds two papers, 28 pages
and 415 labelled regions. Credits for the papers are in [`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md).

## Install

```bash
pip install docugraph-sdk
```

## Use it

```python
from docugraph_sdk import load_export, to_coco, LayoutDataset

# One export file is one document
doc = load_export("my-labels.json")
print(doc.page_count, "pages", doc.counts())

# One line to COCO
to_coco(doc, "annotations.json")

# Or straight into a PyTorch training loop
dataset = LayoutDataset("my-labels.json", images_dir="pages/")
image, target = dataset[0]
print(target["label_names"])  # ['page_header', 'title', 'text', ...]
```

A whole corpus is a directory — every converter takes one:

```python
to_coco("exports/", "annotations.json")  # all documents, one COCO file
```

Hugging Face, in two lines:

```python
from docugraph_sdk import to_hf_dataset

ds = to_hf_dataset("exports/")
ds.push_to_hub("your-org/your-document-dataset")
```

## Why this exists

Document layout models need labelled pages, and producing them is the slow part.
This SDK is the step after labelling: it takes a DocuGraph export and gives you a
training set, in one line, in the format your trainer already expects.

It is Apache-2.0, has **zero required dependencies**, makes no network calls, and
needs no account. Point it at any JSON matching the published schema and it works —
including JSON you produced yourself.

### Two ways to label a PDF, and what each one keeps

There are broadly two approaches. Either the page stays a PDF while you label it, or
each page is rasterised to an image first and labelled as an image. This is a
technical trade-off rather than a question of which tool you use — plenty of good
tools take either route — but it decides what ends up in your training data.

| | Page stays a PDF | Page rasterised to an image |
| --- | --- | --- |
| Box coordinates | PDF points, exact at any zoom | Pixels, fixed to the chosen DPI |
| Embedded text layer | Available | Discarded; recovered via OCR, with OCR's errors |
| Per-word geometry | Available | Not available |
| Font id, size, colour | Available | Not available |
| Rotated / skewed text | Representable as a quad | Approximated by an upright box |
| Re-rendering at another DPI | Re-derive from source | Re-label, or accept the resampling |
| Page count cost | One file | One image per page to store and move |

This format takes the first route, and the SDK is built around what that leaves you
with:

- **Corner-form geometry in PDF points** — `[x0, y0, x1, y1]`, origin top-left — so
  boxes stay exact at any zoom.
- **Per-word `text_cells`** — each word with its own corner quad, font id, size,
  colour, and a flag for whether it came from the PDF text layer or from OCR.
- **A measured confidence on every element**, so human-reviewed data and raw model
  output can live in the same file and be filtered apart at convert time.
- **DocLayNet-compatible classes**, plus three that go beyond it.

If your pipeline rasterises pages anyway — plenty do, and for image-first models it
is the right call — most of the above will not matter to you, and a simpler image
annotation tool is likely the better fit.

**Being straight about what is open here:** this SDK is Apache-2.0 and works
standalone. The layout model and the web application are not open source; they are a
hosted product. If you want a fully self-hostable annotation stack,
[pawls](https://github.com/allenai/pawls) and
[Label Studio](https://github.com/HumanSignal/label-studio) are good, and we mean
that.

## Export formats

| Target | Function | Status |
| --- | --- | --- |
| COCO object detection | `to_coco()` | Supported |
| DocLayNet-style JSON | `to_doclaynet()` | Supported |
| Hugging Face `datasets` | `to_hf_dataset()` | Supported |
| YOLO (txt + data.yaml) | `to_yolo()` | Supported |
| PyTorch `Dataset` (layout) | `LayoutDataset` | Supported |
| PyTorch `Dataset` (reading order) | `ReadingOrderDataset` | Experimental — see below |
| Label Studio JSON (import) | `from_label_studio()` | Planned — see issue #7 |
| Pascal VOC | — | Open — contributions welcome |

Missing one you need? [Open a format request](https://github.com/aiasset-management/docugraph-sdk/issues/new?template=format_request.yml).

**On `ReadingOrderDataset`.** The schema carries a `reading_order` field and the loader
reads it, but it is marked experimental for an honest reason: across the 154-export
reference corpus — 37,625 elements — not one carries a value for it. The code path is
tested against synthetic data only. Treat it as untested against real output until that
changes.

**On YOLO output and AGPL.** Writing YOLO label files carries no licence obligation; they
are plain text. But the usual trainer for them,
[`ultralytics`](https://github.com/ultralytics/ultralytics), is AGPL-3.0. Nothing in this
SDK touches it — if you take YOLO output into `ultralytics`, those terms attach to your
project, not to this one. Worth knowing before it surprises you at review time.

## The format

Fully specified in [`docs/schema.md`](docs/schema.md) and
[`schema/docugraph-v1.schema.json`](schema/docugraph-v1.schema.json), verified against 154
real exports covering 3,099 pages and 37,625 elements.

**The one thing worth knowing up front:** `bbox` is `[x0, y0, x1, y1]` — two corners,
origin top-left, in PDF points. Not `[x, y, width, height]`. Getting that wrong produces
boxes that validate fine and train badly. `Element.xywh()` converts when you need COCO's
convention.

### 20 labels

`text` · `reference_item` · `section_header` · `page_header` · `formula` · `list_item` ·
`page_footer` · `caption` · `picture` · `code` · `formula_number` · `footnote` · `table` ·
`title` · `aside_text` · `checkbox_selected` · `checkbox_unselected` · `document_index` ·
`form` · `key_value_region`

Most follow the [DocLayNet](https://github.com/DS4SD/DocLayNet) /
[Docling](https://github.com/docling-project/docling) taxonomy, so exports line up with the
datasets layout models already train on. Three go beyond it — `reference_item`,
`formula_number`, `aside_text` — which matters for academic and technical documents.

Custom labels are carried through end to end.

### Beyond boxes

Each element also carries `text_cells`: per-word text with its own corner quad, font id,
size, colour, and a flag for whether it came from OCR or the PDF text layer. Rotated and
skewed text is representable, which a bounding box cannot do.

Every element carries a `confidence`. Across the reference corpus the mean is **0.922**
(range 0.30–0.99). Converters keep everything by default — correct for human-reviewed data
— and `min_confidence=` filters raw model output.

## CLI

```bash
docugraph validate my-labels.json     # or a whole directory
docugraph stats exports/
docugraph convert exports/ --to coco --out annotations.json
docugraph convert exports/ --to yolo --out yolo/ --min-confidence 0.8
```

## Where the labels come from

These exports are produced by [DocuGraph Auto Labeler](https://datalabeling.aiasset-management.com/?utm_source=github&utm_medium=readme&utm_campaign=sdk),
a browser tool that segments PDF pages, predicts labels and lets you correct them. Sample
documents run without an account.

This SDK does not require it — point it at any JSON matching the schema.

## Contributing

New converters are the most useful thing you can add, and they are self-contained: one
module, one test file. See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[good first issues](https://github.com/aiasset-management/docugraph-sdk/labels/good%20first%20issue).

## Licence

Apache-2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

The sample export in `examples/` is derived from an open-access paper under CC BY 4.0;
see `examples/README.md` for attribution. The papers in `samples/` are under CC BY 3.0;
see [`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md).

"DocuGraph" and the DocuGraph logo are trademarks of AI Asset Management LLC. The Apache-2.0
licence covers the code in this repository; it does not grant rights to the name or logo.
