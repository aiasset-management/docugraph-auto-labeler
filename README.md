# DocuGraph Auto Labeler

Layout-labelled document data for training document AI models: every region on a PDF
page boxed, labelled and paired with the text inside it, exported as COCO or DocLayNet.

[![License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Sample data](https://img.shields.io/badge/sample%20data-CC%20BY%203.0-lightgrey.svg)](samples/ATTRIBUTION.md)
[![CI](https://github.com/aiasset-management/docugraph-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/aiasset-management/docugraph-sdk/actions/workflows/ci.yml)

**[Try DocuGraph Auto Labeler in your browser](https://aiasset-management.com/datalabeling/)**

This repository shows what DocuGraph produces and gives you real output to work with:
a demo of the labelling, a sample dataset, and examples for reading it. The labelling
model and the web application are a hosted product by AI Asset Management LLC; their
code is not part of this repository.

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

## What DocuGraph does

1. **Upload a PDF.** Each page is processed in the browser app.
2. **Layout detection.** The model finds every region on the page: titles, headers,
   paragraphs, lists, code, formulas, tables, figures, footnotes and references.
3. **Text extraction.** The text inside each region is kept with its box.
4. **Review.** Boxes and labels can be checked and corrected in the app.
5. **Export.** Download the result as a training-ready dataset.

## Export formats

| Format | Status |
| --- | --- |
| COCO object detection (with per-box text) | Supported |
| DocLayNet | Supported |
| Hugging Face `datasets` | Coming soon |
| YOLO | Coming soon |

Need another format? [Open a format request](https://github.com/aiasset-management/docugraph-sdk/issues/new?template=format_request.yml).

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

### Full dataset

A larger COCO-with-text dataset will be published on Hugging Face. Coming soon.

## Examples

Draw the boxes on a sample page and print each region's label and text. Needs only
[Pillow](https://pypi.org/project/pillow/) (`pip install pillow`); run it from the
repository root:

```python
import json
from PIL import Image, ImageDraw

paper = "samples/snapl15_p309_22_wadler"
coco = json.load(open(f"{paper}/snapl15_p309_22_wadler.json", encoding="utf-8"))
names = {c["id"]: c["name"] for c in coco["categories"]}

page = coco["images"][1]                      # page 2
img = Image.open(f"{paper}/{page['file_name']}").convert("RGB")
draw = ImageDraw.Draw(img)

for ann in coco["annotations"]:
    if ann["image_id"] != page["id"]:
        continue
    x, y, w, h = ann["bbox"]                  # pixels, same scale as the image
    draw.rectangle([x, y, x + w, y + h], outline="red", width=3)
    print(f"{names[ann['category_id']]:<15} {ann['text'][:60]}")

img.save("page-with-boxes.png")
```

Because `bbox` is `[x, y, width, height]` in pixels of the page image, the boxes line up
with the PNG as they are. No scaling is needed.

More examples as notebooks are coming soon.

## Roadmap: next phase

- **Python SDK:** converters and loaders for COCO, DocLayNet, Hugging Face, YOLO and
  PyTorch. A preview of the source is in [`src/`](src/); it is not yet released on PyPI.
- **API:** send PDFs and receive labelled output programmatically.
- **Hugging Face dataset:** the full COCO-with-text release.

## Contributing

Issues and format requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

The code in this repository is Apache-2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE).

The papers in [`samples/`](samples/) are under CC BY 3.0; see
[`samples/ATTRIBUTION.md`](samples/ATTRIBUTION.md). The sample export in
[`examples/`](examples/) comes from an open-access paper under CC BY 4.0; see
[`examples/README.md`](examples/README.md).

"DocuGraph" and the DocuGraph logo are trademarks of AI Asset Management LLC. The Apache-2.0
licence covers the code in this repository; it does not grant rights to the name or logo.
