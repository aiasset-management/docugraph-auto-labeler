# DocuGraph Auto Labeler: AI PDF annotation for document layout analysis

**DocuGraph Auto Labeler** turns PDFs into training data for document AI. It detects the
layout of every page (titles, section headers, paragraphs, lists, tables, figures,
formulas, code, footnotes and references), keeps the extracted text with every box, and
exports a ready-to-train **COCO** or **DocLayNet** dataset. Use it for PDF annotation,
document layout detection, data labeling and building datasets for OCR, document parsing
and LLM pipelines.

[![Try it free](https://img.shields.io/badge/try%20it-in%20your%20browser-2563eb.svg)](https://aiasset-management.com/datalabeling/)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aiasset-management/docugraph-auto-labeler/blob/main/examples/notebooks/quickstart_colab.ipynb)
[![Export](https://img.shields.io/badge/export-COCO%20%7C%20DocLayNet-0f766e.svg)](#export-formats-coco-and-doclaynet)
[![Hugging Face dataset](https://img.shields.io/badge/Hugging%20Face-dataset-ffcc4d.svg)](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout)
[![Explore the dataset](https://img.shields.io/badge/explore-labelled%20pages-7c3aed.svg)](https://huggingface.co/spaces/aiasset-management/docugraph-pdf-layout-explorer)
[![Notebook](https://img.shields.io/badge/example-Jupyter%20notebook-f37626.svg)](examples/notebooks/explore_coco_sample.ipynb)
[![License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Sample data](https://img.shields.io/badge/sample%20data-CC%20BY%203.0-lightgrey.svg)](samples/ATTRIBUTION.md)
[![CI](https://github.com/aiasset-management/docugraph-auto-labeler/actions/workflows/ci.yml/badge.svg)](https://github.com/aiasset-management/docugraph-auto-labeler/actions/workflows/ci.yml)

![DocuGraph Auto Labeler demo: upload a PDF, detect the page layout automatically, and export COCO annotations with text](docs/demo.gif)

**[Try DocuGraph Auto Labeler in your browser](https://aiasset-management.com/datalabeling/)** ·
[Dataset on Hugging Face](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout) · [Sample dataset](#datasets) · [Notebook](examples/notebooks/explore_coco_sample.ipynb) ·
[Export formats](#export-formats-coco-and-doclaynet) · [FAQ](#faq)

DocuGraph Auto Labeler is a hosted product by AI Asset Management LLC. This repository
shows what it produces and gives you real output to work with: a demo, a sample COCO
dataset with text, examples for loading it, and a
[2,364-page PDF layout dataset on Hugging Face](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout). The labelling model and the web
application are not part of this repository.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [See it on a real page](#see-it-on-a-real-page-boxes-labels-and-text)
- [Export formats](#export-formats-coco-and-doclaynet)
- [Datasets](#datasets)
- [Examples and notebooks](#examples-and-notebooks)
- [Use cases](#use-cases)
- [FAQ](#faq)
- [Roadmap](#roadmap-next-phase)
- [Citation](#citation)
- [Contributing](#contributing)
- [Licence](#licence)

## Features

- **Automatic layout detection for PDFs.** The model finds and labels the regions on
  each page, so you start from predicted boxes instead of drawing them by hand.
- **Text with every box.** Each region keeps the text extracted from it, so one export
  serves both layout detection and text tasks.
- **15 layout labels.** The 11 DocLayNet classes plus `code`, `reference_item`,
  `formula_number` and `aside_text` for academic and technical documents.
- **Review in a visual editor.** Check boxes and change labels in the browser before you
  export.
- **Layout or reading order.** Build a layout detection dataset or a reading order
  detection dataset from the same upload.
- **Training-ready export.** COCO object detection format with per-box text, or
  DocLayNet. Boxes are in pixels of the page image, so they line up with no scaling.

## How it works

| 1. Upload a PDF | 2. Choose the dataset type | 3. Review the detected layout |
| --- | --- | --- |
| ![Upload screen of DocuGraph Auto Labeler](docs/screenshots/app-upload.png) | ![Dataset type dialog: layout detection or reading order detection](docs/screenshots/app-dataset-type.png) | ![A PDF page with title, section header, text and page footer regions labelled automatically](docs/screenshots/app-layout-labels.png) |

4. **Export** the labelled pages as a COCO or DocLayNet dataset:

![COCO export with text: image entry and three annotations with bbox, category and text](docs/screenshots/coco-json-output.png)

## See it on a real page: boxes, labels and text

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

## Export formats: COCO and DocLayNet

| Format | Status |
| --- | --- |
| COCO object detection (with per-box text) | Supported |
| DocLayNet | Supported |
| Hugging Face `datasets` | Coming soon |
| YOLO | Coming soon |

Need another format? [Open a format request](https://github.com/aiasset-management/docugraph-auto-labeler/issues/new?template=format_request.yml).

## Datasets

### Sample in this repository

[`samples/`](samples/) holds real DocuGraph output in COCO format, ready to load:

| | |
| --- | --- |
| Documents | 2 open-access research papers (SNAPL 2015) |
| Pages | 28, rendered as PNG at 150 DPI (1241 × 1754 px) |
| Labelled regions | 415, each with its extracted text |
| Labels | 15, listed in [`samples/categories.json`](samples/categories.json) |
| Licence | CC BY 3.0, see [`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md) |

```
samples/
├── categories.json
├── ATTRIBUTION.md
├── snapl15_p309_22_wadler/
│   ├── snapl15_p309_22_wadler.json   # COCO: images, annotations, categories
│   └── images/                       # one PNG per page
└── snapl15_p321_23_wang/
    ├── snapl15_p321_23_wang.json
    └── images/
```

The labels are the model's output as exported, without manual correction, so the sample
shows the model as it is, including its mistakes.

### Labels

`caption` · `code` · `footnote` · `formula` · `list_item` · `page_footer` · `page_header` ·
`picture` · `reference_item` · `section_header` · `table` · `text` · `title` ·
`formula_number` · `aside_text`

Eleven of these are the [DocLayNet](https://github.com/DS4SD/DocLayNet) classes, so the data
lines up with what layout models already train on. `code`, `reference_item`,
`formula_number` and `aside_text` go beyond DocLayNet, which matters for academic and
technical documents.

### Full dataset on Hugging Face

[`aiasset-management/docugraph-pdf-layout`](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout) is a larger document layout analysis
dataset made with DocuGraph Auto Labeler:

| | |
| --- | --- |
| Documents | 130 openly licensed research papers, mostly computer science |
| Pages | 2,364 page images |
| Labelled regions | 28,434, each with its extracted text |
| Labels | the same 15 as above |
| Formats | Hugging Face `datasets` (Parquet) and the original COCO JSON |
| Licence | each page keeps its paper's licence: CC BY 4.0 (106 papers) or CC BY 3.0 (24) |

```py
from datasets import load_dataset

ds = load_dataset("aiasset-management/docugraph-pdf-layout", split="train")
```

Like the sample, the labels are the model's output without manual correction.

To look before downloading, the
[DocuGraph PDF Layout explorer](https://huggingface.co/spaces/aiasset-management/docugraph-pdf-layout-explorer) opens any of the 2,364 pages in the browser,
draws the labelled regions and shows the text kept with each one.

**Mirror on GitHub.** The same files are attached to the
[`dataset-v1` release](https://github.com/aiasset-management/docugraph-auto-labeler/releases/tag/dataset-v1),
for anyone who would rather not use Hugging Face. The COCO annotations and the page
images are separate archives, so you can take one without the other, and
`SHA256SUMS.txt` verifies them. Hugging Face remains the better route: it has the
dataset viewer, Parquet streaming and `load_dataset()`.

## Examples and notebooks

### Jupyter notebook

[`examples/notebooks/explore_coco_sample.ipynb`](examples/notebooks/explore_coco_sample.ipynb)
loads the sample, counts labels, draws the layout boxes on a page, prints the text of
every region, crops a region and builds a document outline from the section headers. The
outputs are saved, so you can read it on GitHub without running it. To run it yourself:

```bash
pip install pillow matplotlib notebook
jupyter notebook examples/notebooks/explore_coco_sample.ipynb
```

### Load the COCO file in a few lines

Draw the boxes on a sample page and print each region's label and text. Needs only
[Pillow](https://pypi.org/project/pillow/) (`pip install pillow`); run it from the
repository root:

```python
import json
from PIL import Image, ImageDraw

paper = "samples/snapl15_p309_22_wadler"
coco = json.load(open(f"{paper}/snapl15_p309_22_wadler.json", encoding="utf-8"))
names = {c["id"]: c["name"] for c in coco["categories"]}

page = coco["images"][1]  # page 2
img = Image.open(f"{paper}/{page['file_name']}").convert("RGB")
draw = ImageDraw.Draw(img)

for ann in coco["annotations"]:
    if ann["image_id"] != page["id"]:
        continue
    x, y, w, h = ann["bbox"]  # pixels, same scale as the image
    draw.rectangle([x, y, x + w, y + h], outline="red", width=3)
    print(f"{names[ann['category_id']]:<15} {ann['text'][:60]}")

img.save("page-with-boxes.png")
```

Because `bbox` is `[x, y, width, height]` in pixels of the page image, the boxes line up
with the PNG as they are. No scaling is needed. Any tool that reads COCO can open the
JSON file together with its `images/` folder.

## Use cases

- **Train a document layout detection model.** Use the COCO export as object detection
  training data, or fine-tune a model trained on DocLayNet with matching classes.
- **Prepare documents for LLM and RAG pipelines.** Region labels and text let you keep
  headings, drop page headers and footers, and split documents by section instead of by
  character count.
- **Build reading order datasets.** Create a reading order detection dataset from the
  same PDFs.
- **Evaluate PDF parsers and OCR.** Compare another tool's regions and text against a
  labelled page.
- **Speed up manual annotation.** Start from predicted labels and correct them in the
  editor instead of drawing every box by hand.

## FAQ

**What is DocuGraph Auto Labeler?**
A browser-based PDF annotation tool. It detects the layout of each page, labels every
region, keeps the text inside it, and exports a dataset for training document AI models.

**Can I try it for free?**
Yes, you can label PDFs in the browser at
[aiasset-management.com/datalabeling](https://aiasset-management.com/datalabeling/). The
site lists the current upload limits.

**Is the model open source?**
No. The labelling model and the web application are a hosted product. This repository
holds a demo, sample data and examples, with code under Apache-2.0.

**What is in a COCO export?**
The standard COCO `images`, `annotations` and `categories`, plus a `text` field on each
annotation with the text inside the box. `bbox` is `[x, y, width, height]` in pixels of
the page image.

**How does it relate to DocLayNet?**
DocLayNet is a public layout dataset with 11 classes. DocuGraph uses those 11 classes and
adds four more, and it can export in DocLayNet format.

**Are the sample labels checked by hand?**
No. The sample is the model's output exactly as exported, so it shows the model as it
is, including its mistakes.

**Can I use the sample data commercially?**
The sample papers are under CC BY 3.0, which allows commercial use with attribution. See
[`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md) for the credits to keep.

**Is there an API or Python SDK?**
Both are planned for the next phase; see the [roadmap](#roadmap-next-phase).

**Is there a larger dataset?**
Yes. [DocuGraph PDF Layout on Hugging Face](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout) has 2,364 labelled pages from 130
openly licensed papers, in Hugging Face and COCO format.

## Roadmap: next phase

- **Python SDK:** converters and loaders for COCO, DocLayNet, Hugging Face, YOLO and
  PyTorch.
- **API:** send PDFs and receive labelled output programmatically.
- **More export formats:** Hugging Face `datasets` and YOLO.

## Citation

If you use DocuGraph Auto Labeler or its sample data in your work, please cite it.
GitHub shows a "Cite this repository" button based on [`CITATION.cff`](CITATION.cff):

```bibtex
@software{docugraph_auto_labeler,
  title  = {DocuGraph Auto Labeler},
  author = {{AI Asset Management LLC}},
  year   = {2026},
  url    = {https://github.com/aiasset-management/docugraph-auto-labeler}
}
```

When you use the sample data, also credit the source papers listed in
[`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md).

## Contributing

Issues, questions and format requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md),
or [open a format request](https://github.com/aiasset-management/docugraph-auto-labeler/issues/new?template=format_request.yml).

## Licence

The code in this repository is Apache-2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE).

The papers in [`samples/`](samples/) are under CC BY 3.0; see
[`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md).

"DocuGraph" and the DocuGraph logo are trademarks of AI Asset Management LLC. The Apache-2.0
licence covers the code in this repository; it does not grant rights to the name or logo.
