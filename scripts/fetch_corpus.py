"""Fetch a filtered subset of the OpenTelemetry Astronomy Shop into data/raw/."""
import argparse
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW = PROJECT_ROOT / "data" / "raw"

DEMO_REPO = "https://github.com/open-telemetry/opentelemetry-demo.git"
DOCS_REPO = "https://github.com/open-telemetry/opentelemetry.io.git"
TARGET_SERVICES = ("checkout", "cart", "recommendation", "product-catalog", "productcatalog", "ad", "email", "payment", "flagd")
ALLOWED_CODE_EXTS = {".go", ".py", ".ts", ".tsx", ".js", ".java", ".cs", ".rb", ".md", ".json"}
SKIP_DIRS = {"node_modules", "vendor", "pb", "genproto", "proto", "target", "bin", "obj",
             "build", "dist", "__pycache__", ".git", "test", "tests"}
SKIP_SUFFIXES = (".pb.go", "_pb2.py", "_pb2_grpc.py", ".g.cs", ".min.js")
SKIP_FILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock"}
MAX_FILE_BYTES = 80_000
DIAGRAM_EXTS = {".png", ".jpg", ".jpeg", ".mmd"}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def _remove_tree(path: Path) -> None:
    def _retry(func, p, _exc):  # read-only .git packfiles on Windows
        os.chmod(p, stat.S_IWRITE)
        func(p)

    shutil.rmtree(path, onerror=_retry)


def _sparse_clone(repo: str, dest: Path, paths: list[str]) -> None:
    _git("clone", "--depth", "1", "--filter=blob:none", "--no-checkout", repo, str(dest))
    _git("-C", str(dest), "sparse-checkout", "set", *paths)
    _git("-C", str(dest), "checkout")


def _keep_code_file(p: Path) -> bool:
    name = p.name
    return (
        p.suffix in ALLOWED_CODE_EXTS
        and name not in SKIP_FILES
        and not name.startswith("tsconfig")
        and not name.endswith(SKIP_SUFFIXES)
        and p.stat().st_size <= MAX_FILE_BYTES
    )


def fetch_demo_code(dest: Path) -> int:
    tmp = Path(tempfile.mkdtemp(prefix="otel-demo-"))
    count = 0
    try:
        _git("clone", "--depth", "1", "--filter=blob:none", "--no-checkout", DEMO_REPO, str(tmp))
        names = _git("-C", str(tmp), "ls-tree", "-d", "--name-only", "HEAD", "src/").split()
        wanted = [n for n in names if n.split("/")[-1] in TARGET_SERVICES
                  or n.split("/")[-1] in {s + "service" for s in TARGET_SERVICES}]
        if not wanted:
            raise RuntimeError(f"No target service dirs found under src/: {names}")
        _git("-C", str(tmp), "sparse-checkout", "set", *wanted)
        _git("-C", str(tmp), "checkout")
        for rel in wanted:
            svc = tmp / rel
            for root, dirs, files in os.walk(svc):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in files:
                    src = Path(root) / f
                    if _keep_code_file(src):
                        out = dest / svc.name / src.relative_to(svc)
                        out.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, out)
                        count += 1
    finally:
        _remove_tree(tmp)
    return count


def fetch_demo_docs(dest_docs: Path, dest_diagrams: Path) -> tuple[int, int]:
    tmp = Path(tempfile.mkdtemp(prefix="otel-docs-"))
    docs = diagrams = 0
    try:
        _sparse_clone(DOCS_REPO, tmp, ["content/en/docs/demo"])
        base = tmp / "content" / "en" / "docs" / "demo"
        for src in base.rglob("*"):
            if not src.is_file():
                continue
            if src.suffix == ".md":
                out, docs = dest_docs / src.relative_to(base), docs + 1
            elif src.suffix.lower() in DIAGRAM_EXTS:
                out, diagrams = dest_diagrams / src.name, diagrams + 1
            else:
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
    finally:
        _remove_tree(tmp)
    return docs, diagrams


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--force", action="store_true", help="Re-fetch even if data/raw/code is non-empty.")
    args = p.parse_args()
    code_dir = RAW / "code"
    if code_dir.exists() and any(code_dir.iterdir()) and not args.force:
        print("data/raw/code already populated; use --force to re-fetch.")
        return
    code = fetch_demo_code(code_dir)
    docs, diagrams = fetch_demo_docs(RAW / "docs", RAW / "diagrams")
    print(f"Fetched code={code} docs={docs} diagrams={diagrams}")


if __name__ == "__main__":
    main()
