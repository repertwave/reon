from pathlib import Path

from reon import assess, load_model

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_old_example_looks_outdated():
    result = assess((EXAMPLES / "old.html").read_text(encoding="utf-8"))
    assert result["verdict"] == "outdated"
    assert result["reasons"]


def test_modern_example_looks_modern():
    result = assess((EXAMPLES / "modern.html").read_text(encoding="utf-8"))
    assert result["verdict"] == "modern"


def test_empty_page_gets_no_confident_verdict():
    assert assess("")["verdict"] is None


def test_model_file_has_only_two_outputs_with_thresholds():
    model = load_model()
    assert set(model["outputs"]) == {"alt", "modern"}
    assert all(0.5 <= part["threshold"] < 1 for part in model["outputs"].values())
