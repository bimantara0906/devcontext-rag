# devcontext-rag

Hybrid RAG (dense + BM25 + RRF) over polyglot codebases, VLM-normalized architecture diagrams, docs, and incident postmortems. Target corpus: OpenTelemetry Astronomy Shop.

## Architecture

```mermaid
flowchart LR
    A[Code / Docs / Incidents / Diagrams] --> B[Ingest: tree-sitter, markdown, VLM]
    B --> C[Embed: Gemini]
    C --> D[(LanceDB: vector + FTS)]
    Q[Query] --> R[Retriever: dense / BM25 / hybrid RRF]
    D --> R --> G[Gemini grounded answer] --> U[Streamlit UI]
```

## Progress

### Week 1 — Foundation & Corpus (In Progress)
- [x] Workspace setup, dependency pinning, and Streamlit config (`.streamlit/config.toml`, `pyproject.toml`, `requirements*.txt`)
- [x] Core config & LanceDB schema (`src/config.py`, `src/schema.py`) + Streamlit status shell (`app.py`)
- [x] Corpus fetcher & validator (`scripts/fetch_corpus.py`, `scripts/validate_corpus.py`)
- [x] Smoke & validator test suite (`tests/test_workspace_smoke.py`, `tests/test_validate_corpus.py` — 7 passed)
- [x] Fetched OpenTelemetry Astronomy Shop corpus into `data/raw/` (`50` code files, `47` docs, `19` diagrams)
- [ ] Write `>= 12` incident postmortems in `data/incidents/INC-*.md`
- [ ] Curate `>= 30` golden evaluation Q&A pairs (`>= 10` multi-source) in `data/eval_golden.jsonl` and pass `validate_corpus.py --strict`

### Week 2 — Ingestion & Indexing (Scaffolded)
- [ ] Tree-sitter AST code chunking (`src/ingest_code.py`)
- [ ] Markdown & incident postmortem parsing (`src/ingest_docs.py`)
- [ ] VLM diagram-to-markdown normalization (`src/ingest_diagrams.py`)
- [ ] Unified embedding & LanceDB vector + FTS index build (`src/index.py`)

### Week 3 — Retrieval, Generation & Evaluation (Scaffolded)
- [ ] Dense, BM25, and hybrid RRF retriever (`src/retriever.py`)
- [ ] Grounded answer generation with citations (`src/generator.py`)
- [ ] Recall@5 / MRR@5 ablation CLI (`evaluate.py`) & full Streamlit chat UI (`app.py`)

## Quickstart

```powershell
uv venv --python 3.11 .venv
uv pip install -r requirements-dev.txt
copy .env.example .env      # then fill GEMINI_API_KEY
.\.venv\Scripts\pytest.exe
.\.venv\Scripts\python.exe scripts/fetch_corpus.py      # Week 1: fetch code + docs into data/raw/
.\.venv\Scripts\python.exe scripts/validate_corpus.py    # add --strict for the Week 1 targets
.\.venv\Scripts\streamlit.exe run app.py
```

Linux/macOS: use `source .venv/bin/activate` instead of `.\.venv\Scripts\`.

## Layout

```
app.py              Streamlit UI
evaluate.py         Retrieval evaluation CLI
src/                config, schema, ingest_*, index, retriever, generator
data/raw/           Source corpus (code, docs, diagrams)
data/incidents/     Postmortems
data/lancedb/       Pre-built index (committed for Streamlit Cloud)
data/eval_golden.jsonl  Golden Q&A set
scripts/            fetch_corpus.py, validate_corpus.py
tests/              Smoke + validator tests
```

## Evaluation (template)

| Konfigurasi Pipeline | Onboarding Recall@5 | Troubleshooting Recall@5 | Overall MRR@5 | Catatan Temuan |
|---|---|---|---|---|
| Naive Fixed-Chunk (500 char) + Vector Only | 0.xx | 0.xx | 0.xx | Kode terpotong di tengah fungsi; diagram gambar tidak terbaca |
| AST/Header Chunk + VLM Diagram + Vector Only | 0.xx | 0.xx | 0.xx | Pertanyaan konseptual naik, tapi sering meleset pada nama flag/error eksak |
| **AST/Header + VLM Diagram + Hybrid (BM25 + Vector RRF)** | **0.xx** | **0.xx** | **0.xx** | Terbaik untuk pencarian simbol kode, ID insiden, dan alur arsitektur |
