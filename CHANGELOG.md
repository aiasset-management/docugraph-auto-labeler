# Changelog

All notable changes to this project are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - unreleased

Rewritten against the real export format. **The 0.1.0 code never shipped publicly;
had it done so, every converter would have produced wrong geometry.**

### Fixed
- **`bbox` is `[x0, y0, x1, y1]`, not `[x, y, width, height]`.** Confirmed against
  154 real exports: 68% of elements would fall outside the page under the old
  reading. Every converter produced boxes of the wrong size and position, and
  nothing errored. This is the reason for the rewrite.

### Changed
- **Schema promoted v0 → v1**, verified against 3,099 pages and 37,625 elements.
  No longer provisional.
- Parser rewritten for the real shape: top level is `file_name`, `fonts`, `pages`.
  The invented `documents` wrapper, `dataset_type` and top-level `labels` are gone.
- One export file is one document. Converters and datasets now accept a file, a
  directory, an `Export`, or a sequence, via `as_exports()`.
- Default label set expanded from 17 to **20**, adding `reference_item`,
  `formula_number` and `aside_text` — real classes, none of them in DocLayNet.
- `Element.xyxy()` returns the stored corners; `Element.xywh()` converts for COCO.
- Example dataset replaced with a real CC BY 4.0 export instead of a synthetic one.

### Added
- `TextCell` — per-run text with corner quad, font id, size, colour and an OCR flag.
- `Font` — id, name, bold, italic, with `Export.font_index`.
- `Element.details` and `Element.subtype` for `picture` / `table` sub-classification.
- `Element.confidence`, carried into COCO as `score`.
- `min_confidence=` on the COCO converter and `--min-confidence` on the CLI.
- `load_dir()` for reading a corpus.
- `with_text_cells=` on the Hugging Face converter.
- Corner pairs given the wrong way round are normalised rather than rejected.

## [0.1.0] - unreleased

Initial build against a schema reconstructed from the application's interface.
Superseded by 0.2.0 before any public release.

[Unreleased]: https://github.com/aiasset-management/docugraph-auto-labeler/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/aiasset-management/docugraph-auto-labeler/releases/tag/v0.2.0
