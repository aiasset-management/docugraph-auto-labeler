"""Shared input handling for the converters."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import Any

from ..model import Export, Page, load_dir, load_export

__all__ = ["as_exports", "merged_labels", "resolve_namer", "ExportSource"]

ExportSource = Any  # a path, a dict, an Export, a directory, or a sequence of those


def as_exports(source: ExportSource) -> list[Export]:
    """Normalise anything the user might pass into a list of Exports.

    Accepts a single export (path, dict or Export), a directory of exports,
    or a sequence mixing those. One export file is one document, so a corpus
    is simply a list.
    """
    if isinstance(source, Export):
        return [source]
    if isinstance(source, dict):
        return [load_export(source)]
    if isinstance(source, (str, Path)):
        path = Path(source)
        if path.is_dir():
            return load_dir(path)
        return [load_export(path)]
    if isinstance(source, Iterable) and not isinstance(source, (str, bytes)):
        out: list[Export] = []
        for item in source:
            out.extend(as_exports(item))
        return out
    raise TypeError(f"cannot read exports from {type(source).__name__}")


def merged_labels(exports: Sequence[Export]) -> list[str]:
    """One label list across a corpus, preserving declared order.

    Category ids must be identical across every document in a dataset, so
    this is computed once and shared rather than per file.
    """
    if not exports:
        return []
    labels = list(exports[0].labels)
    seen = set(labels)
    for ex in exports[1:]:
        for name in ex.labels:
            if name not in seen:
                labels.append(name)
                seen.add(name)
    return labels


def resolve_namer(
    image_name: Callable[[Export, Page], str] | None,
) -> Callable[[Export, Page], str]:
    """Return the caller's page-image namer, or the default convention."""
    if image_name is not None:
        return image_name

    def default(export: Export, page: Page) -> str:
        return export.page_image_name(page)

    return default
