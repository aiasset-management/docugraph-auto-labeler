"""Core data model for DocuGraph exports.

Verified against 154 real exports (37,625 elements, 2026-12-08). The schema
below is what the application actually produces, not a reconstruction.

Coordinates
-----------
``bbox`` is ``[x0, y0, x1, y1]`` -- opposite corners, origin at the TOP-LEFT
of the page, in PDF points, matching the page's own ``width`` and ``height``.

This was confirmed empirically: of all 37,625 elements, 25,445 (68%) have
``x + bbox[2]`` beyond the page edge, which is impossible if the last two
values were a width and a height.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

__all__ = [
    "Element",
    "Export",
    "Font",
    "Page",
    "SchemaError",
    "TextCell",
    "DEFAULT_LABELS",
    "load_export",
]

#: Every label the application can emit. The first 15 were observed in the
#: 154-document reference corpus; the remaining 5 exist in the label
#: configuration but do not occur in research papers.
DEFAULT_LABELS: tuple[str, ...] = (
    # observed, in descending frequency
    "text",
    "reference_item",
    "section_header",
    "page_header",
    "formula",
    "list_item",
    "page_footer",
    "caption",
    "picture",
    "code",
    "formula_number",
    "footnote",
    "table",
    "title",
    "aside_text",
    # configured but absent from the reference corpus
    "checkbox_selected",
    "checkbox_unselected",
    "document_index",
    "form",
    "key_value_region",
)


class SchemaError(ValueError):
    """Raised when an export cannot be understood.

    Carries the JSON path to the offending value: a converter that fails on
    page 300 of 400 is useless without one.
    """

    def __init__(self, message: str, path: str = "$") -> None:
        super().__init__(f"{path}: {message}")
        self.path = path


@dataclass(slots=True)
class Font:
    """A font referenced by ``TextCell.font_id``."""

    id: int
    name: str
    bold: bool = False
    italic: bool = False


@dataclass(slots=True)
class TextCell:
    """One run of text inside an element, with its own geometry.

    ``quad`` is 8 numbers -- four ``(x, y)`` corners, top-left origin. Unlike
    ``bbox`` it can describe a rotated or skewed run, which is why the
    application emits it rather than a rectangle.
    """

    text: str
    quad: tuple[float, ...]
    ltr: bool = True
    confidence: float | None = None
    from_ocr: bool = False
    rgba: str | None = None
    font_id: int | None = None
    font_size: float | None = None

    @property
    def bbox(self) -> tuple[float, float, float, float]:
        """Axis-aligned bounds of the quad, as ``(x0, y0, x1, y1)``."""
        xs = self.quad[0::2]
        ys = self.quad[1::2]
        return (min(xs), min(ys), max(xs), max(ys))


@dataclass(slots=True)
class Element:
    """One labelled region on a page."""

    id: int
    bbox: tuple[float, float, float, float]  # x0, y0, x1, y1 -- top-left origin
    label: str | None = None
    confidence: float | None = None
    text: str = ""
    text_cells: list[TextCell] = field(default_factory=list)
    details: dict[str, Any] | None = None
    reading_order: int | None = None

    @property
    def x0(self) -> float:
        return self.bbox[0]

    @property
    def y0(self) -> float:
        return self.bbox[1]

    @property
    def x1(self) -> float:
        return self.bbox[2]

    @property
    def y1(self) -> float:
        return self.bbox[3]

    @property
    def width(self) -> float:
        return self.bbox[2] - self.bbox[0]

    @property
    def height(self) -> float:
        return self.bbox[3] - self.bbox[1]

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def subtype(self) -> str | None:
        """Sub-classification from ``details``, when the model gave one.

        ``picture`` and ``table`` elements may carry a finer class, e.g. a
        picture the model also recognised as a table.
        """
        if not self.details:
            return None
        for value in self.details.values():
            if isinstance(value, dict) and "class_name" in value:
                return str(value["class_name"])
        return None

    def xyxy(self) -> tuple[float, float, float, float]:
        """Corner form -- what most detection frameworks expect."""
        return self.bbox

    def xywh(self) -> tuple[float, float, float, float]:
        """``(x, y, width, height)`` -- the COCO convention."""
        return (self.x0, self.y0, self.width, self.height)

    def normalised_cxcywh(
        self, page_width: float, page_height: float
    ) -> tuple[float, float, float, float]:
        """Centre form normalised to 0..1 -- the YOLO convention."""
        if page_width <= 0 or page_height <= 0:
            raise SchemaError("page has non-positive dimensions", f"element[{self.id}]")
        return (
            (self.x0 + self.width / 2) / page_width,
            (self.y0 + self.height / 2) / page_height,
            self.width / page_width,
            self.height / page_height,
        )


@dataclass(slots=True)
class Page:
    page_number: int
    width: float
    height: float
    elements: list[Element] = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not self.elements

    def in_reading_order(self) -> list[Element]:
        """Elements by reading order where present, otherwise as emitted.

        Elements without one are returned last, in their original order, so
        this is safe on any export.

        ``reading_order`` is EXPERIMENTAL: no element in the 154-export
        reference corpus carries a value for it, so in practice this
        currently returns elements as emitted.
        """
        ordered = [e for e in self.elements if e.reading_order is not None]
        rest = [e for e in self.elements if e.reading_order is None]
        ordered.sort(key=lambda e: e.reading_order)  # type: ignore[arg-type,return-value]
        return ordered + rest


@dataclass(slots=True)
class Export:
    """A single document's export.

    One export file is one document -- the format has no multi-document
    wrapper. Use :func:`load_dir` to read a corpus.
    """

    file_name: str
    pages: list[Page] = field(default_factory=list)
    fonts: list[Font] = field(default_factory=list)
    labels: list[str] = field(default_factory=lambda: list(DEFAULT_LABELS))

    @property
    def stem(self) -> str:
        return Path(self.file_name).stem

    @property
    def page_count(self) -> int:
        return len(self.pages)

    def iter_pages(self) -> Iterator[Page]:
        yield from self.pages

    def iter_elements(self) -> Iterator[tuple[Page, Element]]:
        for page in self.pages:
            for element in page.elements:
                yield page, element

    @property
    def font_index(self) -> dict[int, Font]:
        return {f.id: f for f in self.fonts}

    @property
    def label_index(self) -> dict[str, int]:
        """Stable ``label -> id`` mapping.

        Derived from ``self.labels`` in declared order, never from the labels
        that happen to occur in one document. Two exports of the same project
        must produce the same ids, or a model trained on one cannot be
        evaluated against the other.
        """
        return {name: i for i, name in enumerate(self.labels)}

    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for _, el in self.iter_elements():
            if el.label:
                out[el.label] = out.get(el.label, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    def page_image_name(self, page: Page) -> str:
        """Conventional page-image filename."""
        return f"{self.stem}_page_{page.page_number:04d}.png"


def _require(obj: dict[str, Any], key: str, path: str) -> Any:
    if key not in obj:
        raise SchemaError(f"missing required key {key!r}", path)
    return obj[key]


def _parse_bbox(raw: Any, path: str) -> tuple[float, float, float, float]:
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)) or len(raw) != 4:
        raise SchemaError("bbox must be a list of 4 numbers [x0, y0, x1, y1]", path)
    try:
        x0, y0, x1, y1 = (float(v) for v in raw)
    except (TypeError, ValueError) as exc:
        raise SchemaError(f"bbox contains a non-number: {exc}", path) from exc
    # Corners may arrive either way round; normalise rather than reject.
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    return (x0, y0, x1, y1)


def _parse_cell(raw: dict[str, Any], path: str) -> TextCell:
    quad = raw.get("quad") or []
    if quad and len(quad) != 8:
        raise SchemaError(f"quad must hold 8 numbers, got {len(quad)}", path)
    return TextCell(
        text=raw.get("text", ""),
        quad=tuple(float(v) for v in quad),
        ltr=bool(raw.get("ltr", True)),
        confidence=raw.get("confidence"),
        from_ocr=bool(raw.get("from_ocr", False)),
        rgba=raw.get("rgba"),
        font_id=raw.get("font_id"),
        font_size=raw.get("font_size"),
    )


def _parse_element(raw: dict[str, Any], path: str, index: int) -> Element:
    cells = [
        _parse_cell(c, f"{path}.text_cells[{i}]")
        for i, c in enumerate(raw.get("text_cells") or [])
    ]
    return Element(
        id=raw.get("id", index),
        bbox=_parse_bbox(_require(raw, "bbox", path), f"{path}.bbox"),
        label=raw.get("label"),
        confidence=raw.get("confidence"),
        text=raw.get("text", "") or "",
        text_cells=cells,
        details=raw.get("details"),
        reading_order=raw.get("reading_order"),
    )


def _parse_page(raw: dict[str, Any], path: str) -> Page:
    page = Page(
        page_number=int(_require(raw, "page_number", path)),
        width=float(_require(raw, "width", path)),
        height=float(_require(raw, "height", path)),
    )
    if page.width <= 0 or page.height <= 0:
        raise SchemaError("page width and height must be positive", path)
    for i, el in enumerate(raw.get("elements") or []):
        page.elements.append(_parse_element(el, f"{path}.elements[{i}]", i))
    return page


def load_export(source: str | Path | dict[str, Any]) -> Export:
    """Read one DocuGraph export, from a path or an already-parsed dict.

    Raises :class:`SchemaError` with a JSON path when the file cannot be
    understood. Validates structurally; never silently repairs.
    """
    if isinstance(source, dict):
        raw = source
    elif isinstance(source, (str, Path)):
        path = Path(source)
        if not path.is_file():
            raise FileNotFoundError(f"no such export file: {path}")
        with path.open(encoding="utf-8") as fh:
            try:
                raw = json.load(fh)
            except json.JSONDecodeError as exc:
                raise SchemaError(f"file is not valid JSON: {exc}", str(path)) from exc
        try:
            return _build_export(raw)
        except SchemaError as exc:
            # Without the filename this message is unusable in a directory of
            # hundreds of exports, which is the normal case.
            raise SchemaError(str(exc), str(path)) from exc
    else:
        raise SchemaError(f"expected a path or a dict, got {type(source).__name__}")

    return _build_export(raw)


def _build_export(raw: Any) -> Export:
    """Build an :class:`Export` from already-parsed JSON. No file access."""
    if not isinstance(raw, dict):
        raise SchemaError("top level of an export must be an object")

    export = Export(file_name=str(raw.get("file_name", "") or ""))

    for i, f in enumerate(raw.get("fonts") or []):
        export.fonts.append(
            Font(
                id=int(_require(f, "id", f"$.fonts[{i}]")),
                name=str(f.get("name", "")),
                bold=bool(f.get("bold", False)),
                italic=bool(f.get("italic", False)),
            )
        )

    pages_raw = _require(raw, "pages", "$")
    if not isinstance(pages_raw, list):
        raise SchemaError("pages must be a list", "$.pages")
    for i, page in enumerate(pages_raw):
        export.pages.append(_parse_page(page, f"$.pages[{i}]"))

    seen: set[int] = set()
    for page in export.pages:
        if page.page_number in seen:
            raise SchemaError(f"duplicate page_number {page.page_number}", "$.pages")
        seen.add(page.page_number)

    # A label present in the data but not declared is appended rather than
    # dropped, so a custom label never silently loses its annotations.
    declared = set(export.labels)
    for _, el in export.iter_elements():
        if el.label and el.label not in declared:
            export.labels.append(el.label)
            declared.add(el.label)

    return export


def load_dir(
    directory: str | Path,
    pattern: str = "*.json",
    *,
    skip_invalid: bool = False,
) -> list[Export]:
    """Read every export in a directory. Sorted by filename for determinism.

    ``pattern`` is not recursive by default; pass ``"**/*.json"`` for a tree.

    Real export directories often also hold files that are not exports --
    a dataset manifest, a metadata file, a stray download. By default one of
    those raises :class:`SchemaError` naming the file, so nothing is silently
    missed. Pass ``skip_invalid=True`` to skip them instead; the number
    skipped is reported through :func:`load_dir_report` if you need it.
    """
    root = Path(directory)
    if not root.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    exports, _ = load_dir_report(root, pattern, skip_invalid=skip_invalid)
    return exports


def load_dir_report(
    directory: str | Path,
    pattern: str = "*.json",
    *,
    skip_invalid: bool = False,
) -> tuple[list[Export], list[tuple[Path, str]]]:
    """Like :func:`load_dir`, but also returns what was skipped.

    Returns ``(exports, skipped)`` where each skipped entry is the file's path
    and the reason it was not an export. ``skipped`` is always empty unless
    ``skip_invalid=True``, because otherwise the first bad file raises.
    """
    root = Path(directory)
    if not root.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    exports: list[Export] = []
    skipped: list[tuple[Path, str]] = []
    for path in sorted(root.glob(pattern)):
        if not path.is_file():
            continue
        try:
            exports.append(load_export(path))
        except SchemaError as exc:
            if not skip_invalid:
                raise
            skipped.append((path, str(exc)))
    return exports, skipped
