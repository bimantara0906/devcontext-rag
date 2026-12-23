from pathlib import Path


def parse_markdown_docs(doc_path: Path, service_name: str = "global") -> list[dict]:
    raise NotImplementedError("Week 2: heading-based markdown chunking")


def parse_incident_report(incident_path: Path) -> list[dict]:
    raise NotImplementedError("Week 2: incident postmortem parsing (YAML frontmatter + severity)")
