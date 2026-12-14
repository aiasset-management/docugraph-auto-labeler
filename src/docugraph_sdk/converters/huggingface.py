"""Hugging Face `datasets` export.

`datasets` is an optional dependency: pip install docugraph-sdk[hf]
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from ..model import Export, Page
from ._common import ExportSource, as_exports, merged_labels, resolve_namer

__all__ = ["to_hf_dataset", "iter_records"]


def iter_records(
    source: ExportSource,
    *,
    images_dir: str | Path | None = None,
    image_name: Callable[[Export, Page], str] | None = None,
    with_text_cells: bool = False,
) -> Iterator[dict[str, Any]]:
    """Yield one record per page. Works without `datasets` installed."""
    exports = as_exports(source)
    index = {n: i for i, n in enumerate(merged_labels(exports))}
    base = Path(images_dir) if images_dir else None

    namer = resolve_namer(image_name)
    for export in exports:
        for page in export.pages:
            fname = namer(export, page)
            labelled = [(e, e.label) for e in page.elements if e.label is not None]
            rec: dict[str, Any] = {
                "document": export.file_name,
                "page_number": page.page_number,
                "width": page.width,
                "height": page.height,
                "image_path": str(base / fname) if base else fname,
                "bboxes": [list(e.bbox) for e, _ in labelled],
                "labels": [index[n] for _, n in labelled],
                "label_names": [n for _, n in labelled],
                "texts": [e.text for e, _ in labelled],
                "confidences": [e.confidence or 0.0 for e, _ in labelled],
            }
            if with_text_cells:
                rec["cell_texts"] = [[c.text for c in e.text_cells] for e, _ in labelled]
                rec["cell_quads"] = [
                    [list(c.quad) for c in e.text_cells] for e, _ in labelled
                ]
            yield rec


def to_hf_dataset(
    source: ExportSource,
    *,
    images_dir: str | Path | None = None,
    with_images: bool = False,
) -> Any:
    """Build a `datasets.Dataset`, one row per page."""
    try:
        from datasets import Dataset, Features, Image, Sequence, Value
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise ImportError(
            "to_hf_dataset needs the 'datasets' package. "
            "Install it with: pip install 'docugraph-sdk[hf]'"
        ) from exc

    records = list(iter_records(source, images_dir=images_dir))

    features = Features(
        {
            "document": Value("string"),
            "page_number": Value("int32"),
            "width": Value("float32"),
            "height": Value("float32"),
            "image_path": Value("string"),
            "bboxes": Sequence(Sequence(Value("float32"), length=4)),
            "labels": Sequence(Value("int32")),
            "label_names": Sequence(Value("string")),
            "texts": Sequence(Value("string")),
            "confidences": Sequence(Value("float32")),
        }
    )

    ds = Dataset.from_list(records, features=features)
    if with_images:
        ds = ds.add_column("image", [r["image_path"] for r in records])
        ds = ds.cast_column("image", Image())
    return ds
