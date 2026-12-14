"""Convert a DocuGraph export to COCO and inspect what came out.

python examples/01_export_to_coco.py
"""

from pathlib import Path

from docugraph_sdk import load_export, to_coco

HERE = Path(__file__).parent
EXPORT = HERE / "sample-layout-export.json"


def main() -> None:
    doc = load_export(EXPORT)

    print(f"document:  {doc.file_name}")
    print(f"pages:     {doc.page_count}")
    print()
    print("label distribution:")
    for name, count in doc.counts().items():
        print(f"  {name:<16} {count}")

    # bbox is [x0, y0, x1, y1] with a top-left origin. COCO wants [x, y, w, h];
    # the converter does that for you, but here is the difference in the raw.
    first = doc.pages[0].elements[0]
    print()
    print(f"first element: {first.label}")
    print(f"  bbox (corners)  {[round(v, 1) for v in first.bbox]}")
    print(f"  xywh (COCO)     {[round(v, 1) for v in first.xywh()]}")
    print(f"  confidence      {first.confidence}")

    out = HERE / "out" / "annotations.json"
    coco = to_coco(doc, out)

    print()
    print(f"wrote {out}")
    print(f"  images       {len(coco['images'])}")
    print(f"  annotations  {len(coco['annotations'])}")
    print(f"  categories   {len(coco['categories'])}")


if __name__ == "__main__":
    main()
