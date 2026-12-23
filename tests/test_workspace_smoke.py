import lancedb
import pytest
from lancedb.index import FTS
from pydantic import ValidationError

from src.config import EMBED_DIM, load_settings
from src.schema import DocumentChunk, make_chunk_id


def _chunk(cid="a", text="hello", **kw):
    base = dict(
        chunk_id=cid, text=text, vector=[0.0] * EMBED_DIM,
        source_type="code", service_name="cart", source_path="src/x.go",
    )
    base.update(kw)
    return DocumentChunk(**base)


def test_make_chunk_id_normalizes_windows_paths():
    a = make_chunk_id("src\\checkout\\main.go", 1, "x")
    assert a == make_chunk_id("src/checkout/main.go", 1, "x")
    assert a != make_chunk_id("src/checkout/main.go", 2, "x")
    assert a != make_chunk_id("src/checkout/main.go", 1, "y")


def test_document_chunk_schema_validation():
    _chunk()
    for bad in ({"source_type": "pdf"}, {"severity": "HIGH"}, {"text": "   "}):
        with pytest.raises(ValidationError):
            _chunk(**bad)


def test_settings_trust_boundary(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    s = load_settings()
    with pytest.raises(RuntimeError):
        s.require_api_key()
    monkeypatch.setenv("GEMINI_API_KEY", "your_gemini_api_key_here")
    with pytest.raises(RuntimeError):
        load_settings().require_api_key()


def test_lancedb_embedded_vector_and_native_fts():
    # memory:// avoids on-disk manifest hard links, which the Windows sandbox blocks.
    db = lancedb.connect("memory://smoke")
    v1 = [1.0] + [0.0] * (EMBED_DIM - 1)
    v2 = [0.0, 1.0] + [0.0] * (EMBED_DIM - 2)
    table = db.create_table("chunks", schema=DocumentChunk, mode="overwrite")
    table.add([
        _chunk("cart", "func EmptyCart clears the cart", vector=v1),
        _chunk("email", "emailMemoryLeak caused OOM in email service", vector=v2,
               source_type="incident", service_name="email"),
    ])
    table.create_index("text", config=FTS(with_position=True), replace=True)
    assert table.search(v1).limit(1).to_pydantic(DocumentChunk)[0].chunk_id == "cart"
    hits = table.search("emailMemoryLeak", query_type="fts").limit(1).to_pydantic(DocumentChunk)
    assert hits[0].chunk_id == "email"


def test_tree_sitter_parsers_load():
    from tree_sitter_language_pack import get_parser

    for lang, code in (("python", b"x = 1\n"), ("go", b"package main\n")):
        assert get_parser(lang).parse(code).root_node.has_error is False
