"""Week 1 verifiable check: validate incidents and the golden eval set."""
import argparse
import json
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REQUIRED_INCIDENT_SECTIONS = ("## Symptoms", "## Root Cause", "## Resolution")
VALID_SEVERITIES = {"SEV-1", "SEV-2", "SEV-3", "SEV-4"}
VALID_CATEGORIES = {"onboarding", "troubleshooting"}


def validate_incident_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return [f"{path.name}: missing YAML frontmatter"]
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return [f"{path.name}: unterminated YAML frontmatter"]
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as e:
        return [f"{path.name}: invalid YAML ({e})"]
    errors = []
    for key in ("service", "date"):
        if not str(meta.get(key, "")).strip():
            errors.append(f"{path.name}: missing '{key}'")
    if meta.get("severity") not in VALID_SEVERITIES:
        errors.append(f"{path.name}: severity must be one of {sorted(VALID_SEVERITIES)}")
    for section in REQUIRED_INCIDENT_SECTIONS:
        if section not in parts[2]:
            errors.append(f"{path.name}: missing section '{section}'")
    return errors


def validate_eval_golden(golden_path: Path, project_root: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    stats = {"total": 0, "onboarding": 0, "troubleshooting": 0, "multi_source": 0}
    seen: set[str] = set()
    lines = golden_path.read_text(encoding="utf-8").splitlines() if golden_path.exists() else []
    for n, line in enumerate(l for l in lines if l.strip()):
        tag = f"line {n + 1}"
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"{tag}: invalid JSON ({e})")
            continue
        stats["total"] += 1
        rid = row.get("id")
        if not isinstance(rid, str) or not rid.strip():
            errors.append(f"{tag}: missing 'id'")
        elif rid in seen:
            errors.append(f"{tag}: duplicate id '{rid}'")
        else:
            seen.add(rid)
        cat = row.get("category")
        if cat in VALID_CATEGORIES:
            stats[cat] += 1
        else:
            errors.append(f"{tag}: category must be one of {sorted(VALID_CATEGORIES)}")
        if not str(row.get("question", "")).strip():
            errors.append(f"{tag}: missing 'question'")
        sources = row.get("expected_sources")
        if not isinstance(sources, list) or not sources or not all(isinstance(s, str) for s in sources):
            errors.append(f"{tag}: 'expected_sources' must be a non-empty list of strings")
            continue
        if len(sources) > 1:
            stats["multi_source"] += 1
        for s in sources:
            clean = s.split(":")[0]  # strip optional :start-end line range
            if not (project_root / clean).is_file():
                errors.append(f"{tag}: expected source not found: {clean}")
    return errors, stats


def _count(path: Path) -> int:
    return sum(1 for p in path.rglob("*") if p.is_file() and p.name != ".gitkeep") if path.exists() else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--strict", action="store_true", help="Also enforce the final Week 1 targets.")
    args = ap.parse_args()
    raw, inc_dir = PROJECT_ROOT / "data" / "raw", PROJECT_ROOT / "data" / "incidents"
    incidents = sorted(inc_dir.glob("INC-*.md"))
    errors = [e for f in incidents for e in validate_incident_file(f)]
    golden_errors, g = validate_eval_golden(PROJECT_ROOT / "data" / "eval_golden.jsonl", PROJECT_ROOT)
    errors += golden_errors

    counts = {"code": _count(raw / "code"), "docs": _count(raw / "docs"), "diagrams": _count(raw / "diagrams")}
    checks = [
        ("code files > 0", counts["code"], counts["code"] > 0),
        ("doc files > 0", counts["docs"], counts["docs"] > 0),
        ("diagrams >= 4", counts["diagrams"], counts["diagrams"] >= 4),
        ("incidents >= 12", len(incidents), len(incidents) >= 12),
        ("golden questions >= 30", g["total"], g["total"] >= 30),
        ("multi-source questions >= 10", g["multi_source"], g["multi_source"] >= 10),
    ]
    for label, value, ok in checks:
        print(f"[{'OK' if ok else '..'}] {label}: {value}")
    for e in errors:
        print("ERROR:", e)
    if errors or (args.strict and not all(ok for _, _, ok in checks)):
        sys.exit(1)


if __name__ == "__main__":
    main()
