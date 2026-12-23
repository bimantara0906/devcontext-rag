import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EMBED_DIM = 768
TABLE_NAME = "chunks"
_PLACEHOLDER_KEY = "your_gemini_api_key_here"


def _read_secret(key: str, default: str = "") -> str:
    value = os.environ.get(key)
    if value:
        return value
    # Only touch st.secrets when Streamlit is already running; keeps offline CLI quiet.
    if "streamlit" in sys.modules:
        try:
            import streamlit as st

            return str(st.secrets.get(key, default))
        except Exception:
            pass
    return default


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gen_model: str = "gemini-3.5-flash-lite"
    vlm_model: str = "gemini-3.8-flash"
    embed_model: str = "gemini-embedding-2"
    embed_dim: int = EMBED_DIM
    lancedb_dir: Path = PROJECT_ROOT / "data" / "lancedb"
    table_name: str = TABLE_NAME

    def require_api_key(self) -> str:
        key = self.gemini_api_key.strip()
        if not key or key == _PLACEHOLDER_KEY:
            raise RuntimeError("GEMINI_API_KEY is missing. Set it in .env or Streamlit secrets.")
        return key


def load_settings() -> Settings:
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    return Settings(
        gemini_api_key=_read_secret("GEMINI_API_KEY"),
        gen_model=_read_secret("GEMINI_GEN_MODEL", Settings.gen_model),
        vlm_model=_read_secret("GEMINI_VLM_MODEL", Settings.vlm_model),
        embed_model=_read_secret("GEMINI_EMBED_MODEL", Settings.embed_model),
    )
