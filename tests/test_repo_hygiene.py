"""Repository-level guards that must hold before the repo is made public.

These are not unit tests of the library. They exist so that a release cannot
ship an unfilled placeholder or a stale version string, regardless of who runs
the release and what they remember to check.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import docugraph_sdk

REPO = Path(__file__).resolve().parent.parent

# Matches our own placeholders ({{LEGAL_ENTITY_NAME}}) and deliberately not
# GitHub Actions expressions, which are lowercase and spaced: ${{ github.ref }}
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")

TEXT_SUFFIXES = {".md", ".py", ".toml", ".json", ".yml", ".yaml", ".cfg", ".txt"}
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "dist",
    "build",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    ".eggs",
}


def _text_files() -> list[Path]:
    out = []
    for path in REPO.rglob("*"):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        if SKIP_DIRS & set(path.relative_to(REPO).parts):
            continue
        out.append(path)
    return out


@pytest.mark.release
def test_no_unfilled_placeholders() -> None:
    """Every {{PLACEHOLDER}} must be filled before the repo goes public.

    Two are expected to remain until the client supplies them. This test is the
    gate: it fails loudly rather than letting a {{...}} appear on a public README.
    """
    found: dict[str, list[str]] = {}
    for path in _text_files():
        if path.name == Path(__file__).name:
            continue
        for match in PLACEHOLDER.findall(path.read_text(encoding="utf-8")):
            found.setdefault(match, []).append(str(path.relative_to(REPO)))

    assert not found, "Unfilled placeholders present — do not publish:\n" + "\n".join(
        f"  {k} in {', '.join(sorted(set(v)))}" for k, v in sorted(found.items())
    )


def _declared_version() -> str:
    """Read project.version out of pyproject.toml.

    Deliberately not via ``tomllib``: that is stdlib only from Python 3.11, and
    this package supports 3.10. Adding ``tomli`` just for one line in one test
    is not worth a dependency, so this reads the single field it needs.
    """
    text = (REPO / "pyproject.toml").read_text(encoding="utf-8")
    project = re.search(r"^\[project\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    assert project, "pyproject.toml has no [project] section"
    match = re.search(r"""^version\s*=\s*["']([^"']+)["']""", project.group(1), re.M)
    assert match, "[project] has no version field"
    return match.group(1)


def test_version_is_consistent() -> None:
    """pyproject, package __version__ and the changelog must agree."""
    declared = _declared_version()

    assert docugraph_sdk.__version__ == declared, (
        f"__version__ is {docugraph_sdk.__version__}, pyproject says {declared}"
    )

    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{declared}]" in changelog, (
        f"CHANGELOG.md has no '## [{declared}]' section"
    )


def test_readme_has_no_broken_local_image() -> None:
    """A README image that does not exist renders as a broken image on GitHub."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    missing = [
        target
        for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme)
        if not target.startswith(("http://", "https://")) and not (REPO / target).exists()
    ]
    assert not missing, f"README references local images that do not exist: {missing}"


def _figures() -> dict:
    import json

    return json.loads((REPO / "docs/corpus-figures.json").read_text(encoding="utf-8"))


def test_no_superseded_corpus_figures_are_quoted() -> None:
    """A figure we have corrected must not survive anywhere in the repo.

    This exists because 3,693 pages was published in the README while the
    actual count was 3,099. The number was wrong in four files at once and
    nothing caught it. Now something does.
    """
    figs = _figures()
    superseded = figs["superseded"]

    forbidden: list[str] = []
    for key, values in superseded.items():
        if key.startswith("_"):
            continue
        for v in values:
            forbidden.append(f"{v:,}" if isinstance(v, int) and v >= 1000 else str(v))

    offences: list[str] = []
    for rel in figs["quoted_in"]:
        text = (REPO / rel).read_text(encoding="utf-8")
        for token in forbidden:
            if token in text:
                offences.append(f"{rel}: contains superseded figure {token}")

    assert not offences, "Superseded corpus figures still published:\n" + "\n".join(
        offences
    )


def test_current_corpus_figures_are_internally_consistent() -> None:
    """The figures file must agree with itself before anything quotes it."""
    figs = _figures()
    labels = figs["labels"]

    assert sum(labels["counts"].values()) == figs["corpus"]["elements"], (
        "per-label counts do not sum to the element total"
    )
    assert len(labels["counts"]) == labels["observed_in_corpus"]
    assert len(labels["counts"]) + len(labels["not_observed"]) == labels["declared_total"]

    proof = figs["geometry_proof"]
    pct = round(proof["impossible_if_read_as_xywh"] / proof["elements_checked"] * 100)
    assert pct == proof["percent"], f"stated {proof['percent']}%, computes to {pct}%"


def test_declared_labels_match_the_figures_file() -> None:
    """DEFAULT_LABELS is the code's copy of the same fact; keep them in step."""
    from docugraph_sdk import DEFAULT_LABELS

    figs = _figures()
    labels = figs["labels"]

    assert len(DEFAULT_LABELS) == labels["declared_total"]
    assert set(labels["counts"]) | set(labels["not_observed"]) == set(DEFAULT_LABELS)
