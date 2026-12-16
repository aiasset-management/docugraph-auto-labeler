# Contributing

Thanks for considering it. The most useful contribution is almost always **a new
export format** — they are self-contained, well-bounded, and each one makes the
project useful to a group of people it currently is not.

## Getting set up

```bash
git clone https://github.com/aiasset-management/docugraph-auto-labeler.git
cd docugraph-auto-labeler
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

That should be the whole setup. If it is not, that is a bug — please open an issue.

## Before you open a pull request

```bash
ruff check . && ruff format . && mypy && pytest
```

CI runs the same four on Python 3.10 through 3.13.

## Adding an export format

A converter is one module and one test file. Use `converters/coco.py` as the model.

1. Create `src/docugraph_sdk/converters/<name>.py` with a `to_<name>()` function
   that accepts `str | Path | Export | dict` and resolves it with `load_export()`.
2. Export it from `converters/__init__.py` and the top-level `__init__.py`.
3. Add it to `_FORMATS` in `cli.py`.
4. Write tests in `tests/test_converters.py`.
5. Add a row to the format table in `README.md` and a line to `CHANGELOG.md`.

**Three things converters get wrong, so please check them:**

- **Empty pages.** A page marked `no_elements` is a deliberate true negative, not
  missing data. Keep it unless the target format genuinely cannot express it, and
  say so in a docstring if you drop it.
- **Label ids.** Derive them from `export.label_index`, which is ordered by the
  declared label set. Never from the labels that happen to appear in the data —
  two exports of one project must produce identical ids.
- **Coordinates.** Internally boxes are `[x, y, width, height]` with the origin at
  the top left. Convert explicitly and test the numbers, not just the shape.

## Tests

Correctness matters more than coverage here: a converter that silently emits
malformed output is worse than one that crashes. Assert on actual coordinate
values and ids, not only that a file was written.

`tests/conftest.py` has a fixture covering the awkward cases — an undeclared
custom label, an element with no reading order, and a deliberately empty page.
Use it.

## Commits and PRs

Small and focused. Conventional Commits (`feat:`, `fix:`, `docs:`) are welcome but
not required. Write the PR body for someone who has not read the issue.

## Reporting bugs

A minimal export file that reproduces the problem is worth more than any
description. Please strip confidential document content first.

## The schema is v0

The export schema is provisional and was reconstructed from the application
rather than from a published specification — see `docs/schema.md`. If you find a
real export that contradicts it, that is a **high-value bug report**. Please open
an issue with the structure that differs.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

Contributions are accepted under the Apache License 2.0, the licence of this
project. You retain copyright in your contribution.
