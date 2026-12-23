import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from validate_corpus import validate_eval_golden, validate_incident_file  # noqa: E402

VALID = "---\nservice: cart\ndate: 2026-01-01\nseverity: SEV-2\n---\n## Symptoms\nx\n## Root Cause\ny\n## Resolution\nz\n"


def test_validate_incident_file_checks_frontmatter_and_sections(tmp_path):
    f = tmp_path / "INC-001.md"
    f.write_text(VALID, encoding="utf-8")
    assert validate_incident_file(f) == []
    f.write_text(VALID.replace("## Root Cause\n", ""), encoding="utf-8")
    assert any("Root Cause" in e for e in validate_incident_file(f))
    f.write_text(VALID.replace("SEV-2", "CRITICAL"), encoding="utf-8")
    assert any("severity" in e for e in validate_incident_file(f))


def test_validate_eval_golden_verifies_existing_files(tmp_path):
    (tmp_path / "data/raw/code/cart").mkdir(parents=True)
    (tmp_path / "data/raw/code/cart/cart.go").write_text("package main", encoding="utf-8")
    (tmp_path / "data/incidents").mkdir(parents=True)
    (tmp_path / "data/incidents/INC-001.md").write_text(VALID, encoding="utf-8")
    golden = tmp_path / "golden.jsonl"
    rows = [
        {"id": "q1", "category": "troubleshooting", "question": "why?",
         "expected_sources": ["data/raw/code/cart/cart.go:1-5", "data/incidents/INC-001.md"]},
        {"id": "q2", "category": "onboarding", "question": "how?",
         "expected_sources": ["data/incidents/INC-999.md"]},
    ]
    golden.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    errors, _ = validate_eval_golden(golden, tmp_path)
    assert len(errors) == 1 and "INC-999" in errors[0]
    rows[1]["expected_sources"] = ["data/incidents/INC-001.md"]
    golden.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    errors, stats = validate_eval_golden(golden, tmp_path)
    assert errors == [] and stats["multi_source"] == 1
