"""PyTorch datasets.

torch and Pillow are optional: pip install docugraph-sdk[torch]
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from .converters._common import ExportSource, as_exports, merged_labels
from .model import Element, Export, Page

__all__ = ["LayoutDataset", "ReadingOrderDataset"]


def _require_torch() -> Any:
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise ImportError(
            "This dataset needs PyTorch. Install it with: "
            "pip install 'docugraph-sdk[torch]'"
        ) from exc
    return torch


class _BaseDataset:
    """One item per page, across one document or a whole corpus."""

    def __init__(
        self,
        source: ExportSource,
        images_dir: str | Path | None = None,
        transform: Callable[[Any], Any] | None = None,
    ) -> None:
        self.exports = as_exports(source)
        self.images_dir = Path(images_dir) if images_dir else None
        self.transform = transform
        self.labels = merged_labels(self.exports)
        self.label_index = {n: i for i, n in enumerate(self.labels)}
        self._pages: list[tuple[Export, Page]] = [
            (ex, pg) for ex in self.exports for pg in ex.pages
        ]

    def __len__(self) -> int:
        return len(self._pages)

    def _load_image(self, export: Export, page: Page) -> Any:
        if self.images_dir is None:
            return None
        try:
            from PIL import Image as PILImage
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "Loading page images needs Pillow. Install it with: "
                "pip install 'docugraph-sdk[torch]'"
            ) from exc
        path = self.images_dir / export.page_image_name(page)
        if not path.is_file():
            raise FileNotFoundError(
                f"page image not found: {path}. Leave images_dir unset to get "
                f"targets only, or pass a matching image_name function."
            )
        img = PILImage.open(path).convert("RGB")
        return self.transform(img) if self.transform else img


class LayoutDataset(_BaseDataset):
    """Pages as ``(image, target)`` in torchvision detection form.

    ``target`` carries ``boxes`` (xyxy), ``labels`` (int64), ``label_names``
    and ``scores``. An empty page yields correctly shaped empty tensors
    rather than None, so it batches as a true negative.
    """

    def __getitem__(self, idx: int) -> tuple[Any, dict[str, Any]]:
        torch = _require_torch()
        export, page = self._pages[idx]
        labelled: list[tuple[Element, str]] = [
            (e, e.label) for e in page.elements if e.label is not None
        ]

        boxes = torch.tensor(
            [list(e.xyxy()) for e, _ in labelled] or [], dtype=torch.float32
        ).reshape(-1, 4)
        labels = torch.tensor(
            [self.label_index[n] for _, n in labelled], dtype=torch.int64
        )
        scores = torch.tensor(
            [e.confidence if e.confidence is not None else 1.0 for e, _ in labelled],
            dtype=torch.float32,
        )

        target = {
            "boxes": boxes,
            "labels": labels,
            "scores": scores,
            "label_names": [n for _, n in labelled],
            "image_id": torch.tensor([idx]),
            "document": export.file_name,
            "page_number": page.page_number,
            "orig_size": torch.tensor([page.height, page.width]),
        }
        return self._load_image(export, page), target


class ReadingOrderDataset(_BaseDataset):
    """Pages as ``(image, target)`` where the target is the reading sequence.

    EXPERIMENTAL. ``reading_order`` is declared in the schema but no element
    in the 154-export reference corpus carries a value for it, so on every
    export seen so far each page yields an empty target. Tested against
    synthetic data only.
    """

    def __getitem__(self, idx: int) -> tuple[Any, dict[str, Any]]:
        torch = _require_torch()
        export, page = self._pages[idx]
        ordered = [e for e in page.in_reading_order() if e.reading_order is not None]

        boxes = torch.tensor(
            [list(e.xyxy()) for e in ordered] or [], dtype=torch.float32
        ).reshape(-1, 4)
        order = torch.tensor([e.reading_order for e in ordered], dtype=torch.int64)

        target = {
            "boxes": boxes,
            "order": order,
            "label_names": [e.label for e in ordered],
            "image_id": torch.tensor([idx]),
            "document": export.file_name,
            "page_number": page.page_number,
        }
        return self._load_image(export, page), target
