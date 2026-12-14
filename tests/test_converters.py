import json

from docugraph_sdk import (
    build_coco,
    iter_records,
    load_export,
    to_coco,
    to_doclaynet,
    to_yolo,
)


def test_coco_shape(sample_export):
    coco = build_coco([load_export(sample_export)])
    assert len(coco["images"]) == 2  # empty page kept
    assert len(coco["annotations"]) == 4  # unlabelled element skipped
    assert min(c["id"] for c in coco["categories"]) == 1


def test_coco_bbox_is_xywh_converted_from_corners(sample_export):
    """COCO wants x,y,w,h. Our source is x0,y0,x1,y1. This is the conversion."""
    coco = build_coco([load_export(sample_export)])
    names = {c["id"]: c["name"] for c in coco["categories"]}
    ann = next(a for a in coco["annotations"] if names[a["category_id"]] == "page_header")
    x, y, w, h = ann["bbox"]
    assert (round(x, 2), round(y, 2)) == (55.94, 32.31)
    assert round(w, 2) == 148.50
    assert round(h, 2) == 18.66
    assert round(ann["area"], 1) == round(w * h, 1)


def test_coco_carries_score_and_subtype(sample_export):
    coco = build_coco([load_export(sample_export)])
    names = {c["id"]: c["name"] for c in coco["categories"]}
    pic = next(a for a in coco["annotations"] if names[a["category_id"]] == "picture")
    assert pic["score"] == 0.55
    assert pic["docugraph_subtype"] == "table"


def test_coco_min_confidence_filter(sample_export):
    coco = build_coco([load_export(sample_export)], min_confidence=0.6)
    assert len(coco["annotations"]) == 2  # 0.87 and 0.96 survive


def test_coco_can_drop_empty_pages(sample_export):
    coco = build_coco([load_export(sample_export)], include_empty_pages=False)
    assert len(coco["images"]) == 1


def test_coco_written_to_disk(sample_export, tmp_path):
    out = tmp_path / "nested" / "ann.json"
    to_coco(sample_export, out)
    assert json.loads(out.read_text())["images"]


def test_coco_across_a_corpus(sample_export):
    a = dict(sample_export)
    b = dict(sample_export, file_name="second.pdf")
    coco = build_coco([load_export(a), load_export(b)])
    assert len(coco["images"]) == 4
    assert coco["info"]["documents"] == 2
    ids = [i["id"] for i in coco["images"]]
    assert ids == sorted(set(ids))  # ids unique and ascending


def test_yolo_writes_empty_file_for_empty_page(sample_export, tmp_path):
    to_yolo(sample_export, tmp_path)
    labels = sorted((tmp_path / "labels" / "train").glob("*.txt"))
    assert len(labels) == 2
    page2 = [p for p in labels if "0002" in p.name][0]
    assert page2.read_text() == ""
    assert "nc: 21" in (tmp_path / "data.yaml").read_text()


def test_yolo_values_normalised(sample_export, tmp_path):
    to_yolo(sample_export, tmp_path)
    page1 = sorted((tmp_path / "labels" / "train").glob("*0001.txt"))[0]
    for line in page1.read_text().splitlines():
        parts = line.split()
        assert all(0.0 <= float(v) <= 1.0 for v in parts[1:])


def test_doclaynet_adds_page_metadata(sample_export, tmp_path):
    data = to_doclaynet(sample_export, tmp_path / "dln.json")
    assert data["images"][0]["doc_name"] == "report.pdf"
    assert data["images"][0]["num_pages"] == 2


def test_hf_records(sample_export):
    recs = list(iter_records(sample_export, images_dir="pages"))
    assert len(recs) == 2
    assert recs[0]["label_names"] == ["page_header", "title", "picture", "stamp"]
    assert recs[0]["image_path"].startswith("pages/")
    assert recs[0]["confidences"][0] == 0.87
    assert recs[1]["bboxes"] == []


def test_hf_with_text_cells(sample_export):
    recs = list(iter_records(sample_export, with_text_cells=True))
    assert recs[0]["cell_texts"][0] == ["Gupta"]
