import hashlib
from typing import Literal

from lancedb.pydantic import LanceModel, Vector
from pydantic import field_validator

from src.config import EMBED_DIM

SourceType = Literal["doc", "diagram", "code", "incident"]
VALID_SOURCE_TYPES = ("doc", "diagram", "code", "incident")
VALID_SEVERITIES = ("", "SEV-1", "SEV-2", "SEV-3", "SEV-4")


def make_chunk_id(source_path: str, start_line: int, content: str) -> str:
    # Normalize slashes so IDs match between Windows ingest and Linux runtime.
    path = source_path.replace("\\", "/").strip()
    return hashlib.sha256(f"{path}:{start_line}:{content}".encode("utf-8")).hexdigest()


class DocumentChunk(LanceModel):
    chunk_id: str
    text: str
    vector: Vector(EMBED_DIM)
    source_type: str
    service_name: str
    source_path: str
    start_line: int = 0
    end_line: int = 0
    image_path: str = ""
    severity: str = ""

    @field_validator("source_type")
    @classmethod
    def _check_source_type(cls, v: str) -> str:
        if v not in VALID_SOURCE_TYPES:
            raise ValueError(f"source_type must be one of {VALID_SOURCE_TYPES}")
        return v

    @field_validator("severity")
    @classmethod
    def _check_severity(cls, v: str) -> str:
        if v not in VALID_SEVERITIES:
            raise ValueError(f"severity must be one of {VALID_SEVERITIES}")
        return v

    @field_validator("text")
    @classmethod
    def _check_text(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text must not be blank")
        return v
