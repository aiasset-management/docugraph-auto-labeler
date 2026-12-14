## What this changes

<!-- One or two sentences. -->

## Why

<!-- The problem it solves. Link an issue if there is one: Fixes #123 -->

## Checklist

- [ ] Tests added or updated
- [ ] `pytest` passes locally
- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] CHANGELOG.md updated under `## [Unreleased]`
- [ ] If this changes the export schema or a converter's output, the change is
      described in the PR body and `docs/schema.md` is updated

## For a new export format

- [ ] Round-trip or golden-file test included
- [ ] Added to the format table in `README.md`
