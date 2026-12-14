# The DocuGraph export format

**Version 1. Verified, not inferred.**

Confirmed against 154 real exports — 3,099 pages, 37,625 elements — on 12 December 2026.
Machine-readable: [`schema/docugraph-v1.schema.json`](../schema/docugraph-v1.schema.json).

One file describes one document. There is no multi-document wrapper; a corpus is a
directory of these files.

## Shape

```json
{
  "file_name": "report.pdf",
  "fonts": [
    { "id": 1, "name": "MyriadPro-Bold", "bold": true, "italic": false }
  ],
  "pages": [
    {
      "page_number": 1,
      "width": 595.28,
      "height": 790.87,
      "elements": [
        {
          "id": 1,
          "label": "page_header",
          "confidence": 0.87,
          "bbox": [55.94, 32.315, 204.438, 50.973],
          "text": "Gupta et al. Genome Biology (2024)",
          "text_cells": [
            {
              "text": "Gupta",
              "quad": [56.6, 33.1, 80.2, 33.1, 80.2, 44.0, 56.6, 44.0],
              "ltr": true,
              "confidence": 1.0,
              "from_ocr": false,
              "rgba": "000000ff",
              "font_id": 1,
              "font_size": 8.0
            }
          ]
        }
      ]
    }
  ]
}
```

## `bbox` — read this one carefully

**`[x0, y0, x1, y1]` — two opposite corners. Origin at the TOP-LEFT of the page.
Units are PDF points, matching the page's own `width` and `height`.**

It is **not** `[x, y, width, height]`. That mistake produces boxes that are the wrong
size and in the wrong place, and nothing errors — COCO still validates, training still
runs, the model is just worse.

How we know, empirically: across all 37,625 elements, **25,445 (68%)** would have
`x + bbox[2]` or `y + bbox[3]` beyond the page edge if the last two values were a size.
One real example on a 595.28pt-wide page:

```
"bbox": [451.9, 33.2, 539.4, 45.7]
```

As corners: an 87.5 × 12.5pt header. As width-and-height it would end at 991pt —
impossible on a 595pt page.

Converting to COCO's `[x, y, w, h]`:

```python
x, y = bbox[0], bbox[1]
w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
```

`Element.xywh()` does this for you.

## Labels — 20 classes

Fifteen occur in the research-paper reference corpus. Counts are the full corpus —
all 37,625 elements across 154 documents, not a sample:

| Label | Count | Label | Count |
| --- | --- | --- | --- |
| `text` | 14,810 | `picture` | 1,129 |
| `reference_item` | 5,988 | `caption` | 1,106 |
| `page_header` | 4,700 | `code` | 885 |
| `section_header` | 2,926 | `page_footer` | 845 |
| `list_item` | 2,040 | `formula_number` | 561 |
| `formula` | 1,639 | `footnote` | 536 |
| | | `table` | 282 |
| | | `title` | 153 |
| | | `aside_text` | 25 |

Five more exist in the label configuration but do not appear in research papers:
`checkbox_selected`, `checkbox_unselected`, `document_index`, `form`, `key_value_region`.

**Relationship to DocLayNet.** Most of these match the DocLayNet / Docling taxonomy, so
exports line up with the datasets layout models are already trained on. Three go beyond
it — `reference_item`, `formula_number` and `aside_text` — which is useful for academic
and technical documents and has no equivalent in DocLayNet.

A label in the data but not in the declared set is appended rather than dropped, so a
custom label never silently loses its annotations.

## `text_cells`

Per-run text with its own geometry — the part of this format with no real equivalent
elsewhere.

| Field | Meaning |
| --- | --- |
| `text` | The run's text |
| `quad` | Eight numbers: four `(x, y)` corners. Unlike `bbox` this can describe rotated or skewed text |
| `ltr` | Text direction |
| `confidence` | Per-run confidence |
| `from_ocr` | `true` when read by OCR rather than from the PDF text layer |
| `rgba` | Colour, 8 hex digits |
| `font_id` | Index into the top-level `fonts` array |
| `font_size` | Points |

`TextCell.bbox` gives the axis-aligned bounds of a quad when you need a rectangle.

## `details`

Sub-classification, on some `picture` and `table` elements — 1,411 of 37,625 in the
reference corpus. Keyed by the element's own label:

```json
"details": { "picture": { "class_name": "table", "confidence": 0.5 } }
```

A picture the model also recognised as a table. `Element.subtype` returns
`class_name` directly.

## `confidence`

Every element carries one. Across the reference corpus: **mean 0.922**, range 0.30–0.99.

Converters keep every element by default, which is correct for human-reviewed data.
Pass `min_confidence=` to filter raw model output.

## Reading order

**Unverified. Treat this section as provisional.**

`reading_order` is declared in the schema, and `Page.in_reading_order()` sorts by it
where present and returns elements as emitted where not — so the same code works either
way. But across the reference corpus of 154 exports and 37,625 elements, **not a single
element carries a value for it**. Every export seen so far is a layout export.

So the field's type and position are specified, and the loader handles it, but neither
has been checked against a real reading-order export. It is tested against synthetic
data only. This section becomes verified on the day one real reading-order export is
available to check against; until then nothing downstream should assume the field is
populated.

## Pages with no elements

A page can have an empty `elements` list. Keep these: they are true negatives, and
dropping them teaches a detector that every page contains something.
`to_coco(include_empty_pages=False)` is available for trainers that cannot handle
empty targets.

## Page images

The export describes geometry; it does not embed page images. Converters that need a
filename use `Export.page_image_name(page)`, which produces
`{document-stem}_page_{NNNN}.png`. Every converter accepts an `image_name` callable to
override it.

## Versioning

This is v1. Breaking changes will bump the major version and be listed in
[CHANGELOG.md](../CHANGELOG.md).
