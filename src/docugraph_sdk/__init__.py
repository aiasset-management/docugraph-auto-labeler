"""docugraph-sdk -- DocuGraph exports into training-ready datasets."""

from .converters import (
    as_exports,
    build_coco,
    iter_records,
    to_coco,
    to_doclaynet,
    to_hf_dataset,
    to_yolo,
)
from .model import (
    DEFAULT_LABELS,
    Element,
    Export,
    Font,
    Page,
    SchemaError,
    TextCell,
    load_dir,
    load_dir_report,
    load_export,
)
from .torch_dataset import LayoutDataset, ReadingOrderDataset

__version__ = "0.2.0"

__all__ = [
    "DEFAULT_LABELS",
    "Element",
    "Export",
    "Font",
    "LayoutDataset",
    "Page",
    "ReadingOrderDataset",
    "SchemaError",
    "TextCell",
    "as_exports",
    "build_coco",
    "iter_records",
    "load_dir",
    "load_dir_report",
    "load_export",
    "to_coco",
    "to_doclaynet",
    "to_hf_dataset",
    "to_yolo",
    "__version__",
]
