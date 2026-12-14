"""COCO object-detection export."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..model import Export, Page
from ._common import ExportSource, as_exports, merged_labels, resolve_namer

__all__ = ["to_coco", "build_coco"]


def build_coco(
    exports: list[Export],
    *,
    image_name: Callable[[Export, Page], str] | None = None,
    include_empty_pages: bool = True,
    min_confidence: float | None = None,
    info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a COCO dict from one or more exports.

    Categories come from the declared label set, not from the labels present
    in the data, so repeated runs keep stable category ids.

    ``include_empty_pages`` keeps pages with no elements. They are true
    negatives; dropping them biases a detector towards over-firing.

    ``min_confidence`` drops low-confidence predictions. Left unset, every
    element is kept -- which is right for a human-reviewed dataset.
    """
    labels = merged_labels(exports)
    categories = [
        {"id": i + 1, "name": name, "supercategory": "layout"}
        for i, name in enumerate(labels)
    ]
    cat_id = {name: i + 1 for i, name in enumerate(labels)}

    images: list[dict[str, Any]] = []
    annotations: list[dict[str, Any]] = []
    image_id = 0
    ann_id = 0

    namer = resolve_namer(image_name)
    for export in exports:
        for page in export.pages:
            if page.is_empty and not include_empty_pages:
                continue
            image_id += 1
            images.append(
                {
                    "id": image_id,
                    "file_name": namer(export, page),
                    "width": page.width,
                    "height": page.height,
                    "docugraph_file_name": export.file_name,
                    "docugraph_page_number": page.page_number,
                }
            )
            for el in page.elements:
                if el.label is None:
                    continue  # an unlabelled detection is not an annotation
                if min_confidence is not None and (el.confidence or 0) < min_confidence:
                    continue
                x, y, w, h = el.xywh()
                ann: dict[str, Any] = {
                    "id": (ann_id := ann_id + 1),
                    "image_id": image_id,
                    "category_id": cat_id[el.label],
                    "bbox": [x, y, w, h],
                    "area": w * h,
                    "iscrowd": 0,
                    "segmentation": [],
                }
                if el.confidence is not None:
                    ann["score"] = el.confidence
                if el.subtype:
                    ann["docugraph_subtype"] = el.subtype
                annotations.append(ann)

    return {
        "info": info
        or {
            "description": "Converted from DocuGraph exports",
            "documents": len(exports),
        },
        "licenses": [],
        "images": images,
        "annotations": annotations,
        "categories": categories,
    }


def to_coco(
    source: ExportSource,
    out_path: str | Path,
    *,
    images_dir: str | Path | None = None,
    include_empty_pages: bool = True,
    min_confidence: float | None = None,
    indent: int | None = 2,
) -> dict[str, Any]:
    """Convert exports to COCO and write the result to ``out_path``."""
    coco = build_coco(
        as_exports(source),
        include_empty_pages=include_empty_pages,
        min_confidence=min_confidence,
    )
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        json.dump(coco, fh, indent=indent)
    return coco
