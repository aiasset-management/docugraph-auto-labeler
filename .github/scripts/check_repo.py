"""Repository checks run by CI.

1. Every COCO file in samples/ is valid: images exist at the stated size, every
   annotation points to a real image and category, and every box lies on the page.
2. The sample figures quoted in README.md match the data.
3. Every local link and image in the Markdown files exists.
4. No unfilled {{PLACEHOLDER}} is left in a text file.
5. The Python example in README.md runs.
6. The notebook in examples/notebooks runs from top to bottom.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def check_samples() -> tuple[int, int, int]:
    declared = json.loads((ROOT / "samples/categories.json").read_text(encoding="utf-8"))
    pages = regions = 0
    for coco_path in sorted((ROOT / "samples").glob("*/*.json")):
        coco = json.loads(coco_path.read_text(encoding="utf-8"))
        rel = coco_path.relative_to(ROOT)
        if coco["categories"] != declared:
            fail(f"{rel}: categories differ from samples/categories.json")
        cat_ids = {c["id"] for c in coco["categories"]}
        sizes = {}
        for im in coco["images"]:
            path = coco_path.parent / im["file_name"]
            if not path.is_file():
                fail(f"{rel}: missing image {im['file_name']}")
                continue
            with Image.open(path) as img:
                if img.size != (im["width"], im["height"]):
                    fail(
                        f"{rel}: {im['file_name']} is {img.size}, JSON says "
                        f"{(im['width'], im['height'])}"
                    )
            sizes[im["id"]] = (im["width"], im["height"])
        for ann in coco["annotations"]:
            where = f"{rel}: annotation {ann['id']}"
            if ann["image_id"] not in sizes:
                fail(f"{where}: unknown image_id {ann['image_id']}")
                continue
            if ann["category_id"] not in cat_ids:
                fail(f"{where}: unknown category_id {ann['category_id']}")
            if not isinstance(ann.get("text"), str):
                fail(f"{where}: text is missing")
            x, y, w, h = ann["bbox"]
            width, height = sizes[ann["image_id"]]
            if (
                w <= 0
                or h <= 0
                or x < -1
                or y < -1
                or x + w > width + 1
                or y + h > height + 1
            ):
                fail(f"{where}: bbox {ann['bbox']} is outside the page")
        pages += len(coco["images"])
        regions += len(coco["annotations"])
    return pages, regions, len(declared)


def check_readme_figures(pages: int, regions: int, labels: int) -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for quoted in (
        f"| Pages | {pages},",
        f"| Labelled regions | {regions},",
        f"| Labels | {labels},",
    ):
        if quoted not in readme:
            fail(f"README.md: sample table does not say '{quoted}'")


def check_links() -> None:
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"(https?:|mailto:|#)", target):
                continue
            path = (md.parent / target.split("#")[0]).resolve()
            if not path.exists():
                fail(f"{md.relative_to(ROOT)}: broken link {target}")


def check_placeholders() -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix not in {".md", ".cff", ".yml", ".yaml", ".txt", ""}:
            continue
        if re.search(
            r"\{\{[A-Z_]+\}\}", path.read_text(encoding="utf-8", errors="ignore")
        ):
            fail(f"{path.relative_to(ROOT)}: unfilled {{{{PLACEHOLDER}}}}")


def check_readme_example() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", readme, flags=re.DOTALL)
    if not blocks:
        fail("README.md: no Python example found")
        return
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "readme_example.py"
        script.write_text(blocks[0].replace('img.save("', f'img.save("{tmp}/'))
        run = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if run.returncode:
            fail(f"README.md: Python example failed\n{run.stderr}")


def check_notebooks() -> None:
    import nbformat
    from nbclient import NotebookClient

    for nb_path in sorted((ROOT / "examples/notebooks").glob("*.ipynb")):
        nb = nbformat.read(nb_path, as_version=4)
        try:
            NotebookClient(
                nb,
                timeout=300,
                kernel_name="python3",
                resources={"metadata": {"path": str(nb_path.parent)}},
            ).execute()
        except Exception as exc:
            fail(f"{nb_path.relative_to(ROOT)}: failed to run\n{exc}")


def main() -> int:
    counts = check_samples()
    check_readme_figures(*counts)
    check_links()
    check_placeholders()
    check_readme_example()
    if "--skip-notebooks" not in sys.argv:
        check_notebooks()
    print(f"samples: {counts[0]} pages, {counts[1]} regions, {counts[2]} labels")
    for e in errors:
        print("ERROR:", e)
    print("OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
