"""DocLayNet-style JSON export.

DocLayNet distributes annotations in COCO form, so this is COCO with the
page-level metadata DocLayNet consumers expect preserved alongside it.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ._common import ExportSource, as_exports
from .coco import build_coco

__all__ = ["to_doclaynet"]


def to_doclaynet(
    source: ExportSource,
    out_path: str | Path,
    *,
    indent: int | None = 2,
) -> dict[str, Any]:
    exports = as_exports(source)
    data = build_coco(exports)

    by_key = {
        (ex.file_name, pg.page_number): (ex, pg) for ex in exports for pg in ex.pages
    }
    for image in data["images"]:
        key = (image["docugraph_file_name"], image["docugraph_page_number"])
        export, page = by_key[key]
        image["doc_name"] = export.file_name
        image["page_no"] = page.page_number
        image["num_pages"] = export.page_count
        image["coco_width"] = page.width
        image["coco_height"] = page.height

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=indent)
    return data
