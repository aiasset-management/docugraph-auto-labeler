"""Command line interface: docugraph <command>."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .converters._common import as_exports, merged_labels
from .model import SchemaError

_FORMATS = ("coco", "yolo", "doclaynet", "hf")


def _load(target: str):
    return as_exports(target)


def _cmd_validate(args: argparse.Namespace) -> int:
    try:
        exports = _load(args.export)
    except (SchemaError, FileNotFoundError, NotADirectoryError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    pages = sum(e.page_count for e in exports)
    elements = sum(1 for ex in exports for _ in ex.iter_elements())
    print(
        f"OK  {len(exports)} document(s), {pages} page(s), {elements} element(s), "
        f"{len(merged_labels(exports))} label(s)"
    )
    return 0


def _cmd_stats(args: argparse.Namespace) -> int:
    exports = _load(args.export)
    counts: dict[str, int] = {}
    confs: list[float] = []
    pages = 0
    empty = 0
    for ex in exports:
        pages += ex.page_count
        for pg in ex.pages:
            if pg.is_empty:
                empty += 1
        for _, el in ex.iter_elements():
            if el.label:
                counts[el.label] = counts.get(el.label, 0) + 1
            if el.confidence is not None:
                confs.append(el.confidence)
    counts = dict(sorted(counts.items(), key=lambda kv: -kv[1]))
    total = sum(counts.values()) or 1

    print(f"documents          {len(exports)}")
    print(f"pages              {pages}  ({empty} with no elements)")
    print(f"elements           {total}")
    print(f"distinct labels    {len(counts)}")
    if confs:
        print(
            f"confidence         mean {sum(confs) / len(confs):.3f}  "
            f"min {min(confs):.2f}  max {max(confs):.2f}"
        )
    print()
    width = max((len(k) for k in counts), default=10)
    top = max(counts.values()) if counts else 1
    for name, n in counts.items():
        bar = "#" * max(1, round(40 * n / top))
        print(f"  {name:<{width}}  {n:>7}  {100 * n / total:5.1f}%  {bar}")
    return 0


def _cmd_convert(args: argparse.Namespace) -> int:
    exports = _load(args.export)
    fmt = args.to

    if fmt == "coco":
        from .converters import to_coco

        to_coco(exports, args.out, min_confidence=args.min_confidence)
    elif fmt == "doclaynet":
        from .converters import to_doclaynet

        to_doclaynet(exports, args.out)
    elif fmt == "yolo":
        from .converters import to_yolo

        to_yolo(exports, args.out)
    elif fmt == "hf":
        from .converters import iter_records

        Path(args.out).write_text(
            "\n".join(
                json.dumps(r) for r in iter_records(exports, images_dir=args.images)
            ),
            encoding="utf-8",
        )
    else:  # pragma: no cover - argparse restricts this
        print(f"unknown format {fmt}", file=sys.stderr)
        return 2

    print(f"wrote {args.out}  ({fmt}, {len(exports)} document(s))")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="docugraph",
        description="Work with DocuGraph exports. Accepts a file or a directory.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", help="check exports against the schema")
    p.add_argument("export", help="a .json export, or a directory of them")
    p.set_defaults(func=_cmd_validate)

    p = sub.add_parser("stats", help="summarise label distribution")
    p.add_argument("export")
    p.set_defaults(func=_cmd_stats)

    p = sub.add_parser("convert", help="convert to a training format")
    p.add_argument("export")
    p.add_argument("--to", required=True, choices=_FORMATS)
    p.add_argument("--out", required=True)
    p.add_argument("--images", default=None, help="directory of page images")
    p.add_argument(
        "--min-confidence",
        type=float,
        default=None,
        help="drop predictions below this confidence",
    )
    p.set_defaults(func=_cmd_convert)

    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (SchemaError, FileNotFoundError, NotADirectoryError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
