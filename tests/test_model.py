import json

import pytest

from docugraph_sdk import (
    DEFAULT_LABELS,
    SchemaError,
    load_dir,
    load_dir_report,
    load_export,
)


def test_loads_real_shape(sample_export):
    ex = load_export(sample_export)
    assert ex.file_name == "report.pdf"
    assert ex.stem == "report"
    assert ex.page_count == 2
    assert len(ex.fonts) == 2
    assert ex.font_index[1].bold is True


def test_counts_skip_unlabelled(sample_export):
    ex = load_export(sample_export)
    assert ex.counts() == {"page_header": 1, "title": 1, "picture": 1, "stamp": 1}


def test_bbox_is_corner_form_not_width_height(sample_export):
    """The regression this whole rewrite exists for."""
    ex = load_export(sample_export)
    header = ex.pages[0].elements[0]
    assert header.bbox == (55.94, 32.315, 204.438, 50.973)
    assert header.x1 == 204.438
    assert round(header.width, 2) == 148.50  # NOT 204.438
    assert round(header.height, 2) == 18.66  # NOT 50.973
    assert round(header.xywh()[2], 2) == 148.50


def test_boxes_stay_inside_the_page(sample_export):
    ex = load_export(sample_export)
    for page, el in ex.iter_elements():
        assert el.x1 <= page.width + 1
        assert el.y1 <= page.height + 1


def test_origin_is_top_left(sample_export):
    ex = load_export(sample_export)
    page = ex.pages[0]
    header = next(e for e in page.elements if e.label == "page_header")
    assert header.y0 < page.height / 2


def test_reversed_corners_are_normalised():
    ex = load_export(
        {
            "file_name": "a.pdf",
            "pages": [
                {
                    "page_number": 1,
                    "width": 100,
                    "height": 200,
                    "elements": [{"id": 1, "bbox": [40, 60, 10, 20], "label": "text"}],
                }
            ],
        }
    )
    assert ex.pages[0].elements[0].bbox == (10.0, 20.0, 40.0, 60.0)


def test_subtype_from_details(sample_export):
    ex = load_export(sample_export)
    pic = next(e for e in ex.pages[0].elements if e.label == "picture")
    assert pic.subtype == "table"
    assert ex.pages[0].elements[0].subtype is None


def test_text_cell_quad_and_bbox(sample_export):
    ex = load_export(sample_export)
    cell = ex.pages[0].elements[0].text_cells[0]
    assert cell.text == "Gupta"
    assert len(cell.quad) == 8
    assert cell.bbox == (56.6, 33.1, 80.2, 44.0)
    assert cell.font_size == 8.0
    assert cell.from_ocr is False


def test_undeclared_label_appended_not_dropped(sample_export):
    ex = load_export(sample_export)
    assert "stamp" in ex.labels
    assert ex.label_index["text"] == 0
    assert ex.label_index["stamp"] == len(DEFAULT_LABELS)


def test_label_index_stable_across_loads(sample_export):
    assert (
        load_export(sample_export).label_index == load_export(sample_export).label_index
    )


def test_default_labels_cover_the_real_corpus():
    for name in ("reference_item", "formula_number", "aside_text", "code", "table"):
        assert name in DEFAULT_LABELS
    assert len(DEFAULT_LABELS) == 20


def test_empty_page(sample_export):
    assert load_export(sample_export).pages[1].is_empty is True


def test_normalised_cxcywh():
    ex = load_export(
        {
            "file_name": "a.pdf",
            "pages": [
                {
                    "page_number": 1,
                    "width": 100,
                    "height": 200,
                    "elements": [{"id": 1, "bbox": [10, 20, 40, 60], "label": "text"}],
                }
            ],
        }
    )
    el = ex.pages[0].elements[0]
    assert el.normalised_cxcywh(100, 200) == (0.25, 0.2, 0.3, 0.2)


@pytest.mark.parametrize(
    "bad,msg",
    [
        ({"file_name": "a.pdf"}, "pages"),
        ({"file_name": "a.pdf", "pages": "nope"}, "list"),
    ],
)
def test_rejects_malformed(bad, msg):
    with pytest.raises(SchemaError) as exc:
        load_export(bad)
    assert msg in str(exc.value)


def test_error_carries_json_path():
    with pytest.raises(SchemaError) as exc:
        load_export(
            {
                "file_name": "a.pdf",
                "pages": [
                    {
                        "page_number": 1,
                        "width": 10,
                        "height": 10,
                        "elements": [{"id": 1, "bbox": [1, 2, 3]}],
                    }
                ],
            }
        )
    assert "$.pages[0].elements[0].bbox" in str(exc.value)


def test_duplicate_page_numbers_rejected():
    pg = {"page_number": 1, "width": 10, "height": 10, "elements": []}
    with pytest.raises(SchemaError, match="duplicate page_number"):
        load_export({"file_name": "a.pdf", "pages": [pg, dict(pg)]})


def test_non_path_non_dict_rejected():
    with pytest.raises(SchemaError):
        load_export([1, 2, 3])


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_export("/nonexistent/export.json")


class TestLoadDirRobustness:
    """A real export directory also holds files that are not exports."""

    def _write(self, tmp_path, name, payload):
        path = tmp_path / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_non_export_json_raises_and_names_the_file(self, tmp_path, sample_export):
        self._write(tmp_path, "a-export.json", sample_export)
        self._write(tmp_path, "dataset-metadata.json", {"title": "x", "licenses": []})

        with pytest.raises(SchemaError) as exc:
            load_dir(tmp_path)

        # The filename is the whole point: without it the message is useless
        # in a directory of hundreds of exports.
        assert "dataset-metadata.json" in str(exc.value)

    def test_skip_invalid_skips_and_reports(self, tmp_path, sample_export):
        self._write(tmp_path, "a-export.json", sample_export)
        self._write(tmp_path, "dataset-metadata.json", {"title": "x"})

        exports, skipped = load_dir_report(tmp_path, skip_invalid=True)

        assert len(exports) == 1
        assert [p.name for p, _ in skipped] == ["dataset-metadata.json"]

    def test_skipped_is_empty_when_everything_parses(self, tmp_path, sample_export):
        self._write(tmp_path, "a-export.json", sample_export)

        exports, skipped = load_dir_report(tmp_path, skip_invalid=True)

        assert len(exports) == 1
        assert skipped == []

    def test_recursive_pattern_reaches_subdirectories(self, tmp_path, sample_export):
        nested = tmp_path / "json"
        nested.mkdir()
        self._write(nested, "a-export.json", sample_export)

        assert load_dir(tmp_path) == []
        assert len(load_dir(tmp_path, "**/*.json")) == 1

    def test_invalid_json_names_the_file(self, tmp_path):
        (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")

        with pytest.raises(SchemaError) as exc:
            load_dir(tmp_path)

        assert "broken.json" in str(exc.value)
