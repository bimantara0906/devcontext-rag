import lancedb
import streamlit as st

from src.config import load_settings


@st.cache_resource
def get_settings():
    return load_settings()


def index_ready(settings) -> bool:
    try:
        return settings.table_name in lancedb.connect(str(settings.lancedb_dir)).table_names()
    except Exception:
        return False


settings = get_settings()
ready = index_ready(settings)

st.title("DevContext RAG — Astronomy Shop")

with st.sidebar:
    st.header("Workspace status")
    st.write("Index:", "✅ ready" if ready else "⏳ not built yet")
    st.write("Generator:", settings.gen_model)
    st.write("VLM:", settings.vlm_model)
    st.write("Embeddings:", settings.embed_model)

st.chat_input("Ask about the codebase...", disabled=not ready)
if not ready:
    st.info("Index belum dibangun. Jalankan `python -m src.index` (Minggu 2).")
