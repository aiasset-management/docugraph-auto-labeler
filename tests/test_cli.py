import json

import pytest

from docugraph_sdk.cli import main


@pytest.fixture
def export_file(tmp_path, sample_export):
    p = tmp_path / "report.json"
    p.write_text(json.dumps(sample_export), encoding="utf-8")
    return p


@pytest.fixture
def export_dir(tmp_path, sample_export):
    d = tmp_path / "corpus"
    d.mkdir()
    (d / "a.json").write_text(json.dumps(sample_export), encoding="utf-8")
    (d / "b.json").write_text(
        json.dumps(dict(sample_export, file_name="second.pdf")), encoding="utf-8"
    )
    return d


def test_validate_ok(export_file, capsys):
    assert main(["validate", str(export_file)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("OK")
    assert "1 document(s)" in out
    assert "2 page(s)" in out
    assert "5 element(s)" in out


def test_validate_a_directory(export_dir, capsys):
    assert main(["validate", str(export_dir)]) == 0
    assert "2 document(s)" in capsys.readouterr().out


def test_validate_rejects_bad_json(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert main(["validate", str(bad)]) == 1
    assert "INVALID" in capsys.readouterr().err


def test_validate_missing_file(tmp_path, capsys):
    assert main(["validate", str(tmp_path / "nope.json")]) == 1
    assert "no such export file" in capsys.readouterr().err


def test_stats(export_file, capsys):
    assert main(["stats", str(export_file)]) == 0
    out = capsys.readouterr().out
    assert "documents          1" in out
    assert "1 with no elements" in out
    assert "confidence" in out
    assert "page_header" in out


@pytest.mark.parametrize(
    "fmt,target",
    [("coco", "a.json"), ("doclaynet", "d.json"), ("hf", "h.jsonl")],
)
def test_convert_file_formats(export_file, tmp_path, fmt, target, capsys):
    out = tmp_path / target
    assert main(["convert", str(export_file), "--to", fmt, "--out", str(out)]) == 0
    assert out.is_file() and out.stat().st_size > 0
    assert fmt in capsys.readouterr().out


def test_convert_a_whole_directory(export_dir, tmp_path, capsys):
    out = tmp_path / "all.json"
    assert main(["convert", str(export_dir), "--to", "coco", "--out", str(out)]) == 0
    assert json.loads(out.read_text())["info"]["documents"] == 2
    assert "2 document(s)" in capsys.readouterr().out


def test_convert_yolo_dir(export_file, tmp_path):
    out = tmp_path / "yolo"
    assert main(["convert", str(export_file), "--to", "yolo", "--out", str(out)]) == 0
    assert (out / "data.yaml").is_file()
    assert list((out / "labels" / "train").glob("*.txt"))


def test_convert_hf_is_jsonl(export_file, tmp_path):
    out = tmp_path / "h.jsonl"
    main(["convert", str(export_file), "--to", "hf", "--out", str(out)])
    lines = out.read_text().strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["document"] == "report.pdf"


def test_min_confidence_flag(export_file, tmp_path):
    out = tmp_path / "a.json"
    main(
        [
            "convert",
            str(export_file),
            "--to",
            "coco",
            "--out",
            str(out),
            "--min-confidence",
            "0.6",
        ]
    )
    assert len(json.loads(out.read_text())["annotations"]) == 2


def test_unknown_format_rejected(export_file):
    with pytest.raises(SystemExit):
        main(["convert", str(export_file), "--to", "nonsense", "--out", "x"])
