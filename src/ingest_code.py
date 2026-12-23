from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".go": "go",
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".js": "javascript",
    ".java": "java",
}


def chunk_code_file(file_path: Path, repo_root: Path) -> list[dict]:
    raise NotImplementedError("Week 2: tree-sitter AST chunking")
