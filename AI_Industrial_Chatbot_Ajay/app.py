"""
Streamlit web chatbot  --  answers Question 6 (deployment, web variant).

Run:
    streamlit run app.py

Then open http://localhost:8501
"""

import time

import streamlit as st

import config

st.set_page_config(
    page_title="Industrial Chatbot",
    page_icon="🏭",
    layout="wide",
)


# ---------------------------------------------------------------------------
# Heavy objects load once and are cached across reruns.
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading models (first run downloads weights)…")
def load_bot():
    from rag_pipeline import RAGChatbot

    return RAGChatbot()


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🏭 Industrial Chatbot")
    st.caption("Retrieval-Augmented Generation over plant documentation")

    st.subheader("Configuration")
    st.write(f"**LLM:** `{config.LLM_MODEL}`")
    st.write(f"**Embeddings:** `{config.EMBEDDING_MODEL}`")
    st.write(f"**Vector store:** FAISS IndexFlatIP")
    st.write(f"**Chunk size:** {config.CHUNK_SIZE} chars "
             f"(overlap {config.CHUNK_OVERLAP})")

    top_k = st.slider("Chunks retrieved (top-k)", 1, 8, config.TOP_K)

    st.subheader("Indexed documents")
    docs = sorted(
        p.name for p in config.DOCS_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in config.SUPPORTED_EXTENSIONS
    )
    if docs:
        for d in docs:
            st.write(f"• {d}")
    else:
        st.warning("No documents in docs/")

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Answers are grounded strictly in the indexed documents. "
               "If the answer is not in them, the bot says so.")


# ---------------------------------------------------------------------------
# Main panel
# ---------------------------------------------------------------------------
st.title("Industrial Technical Support Assistant")

if not config.INDEX_PATH.exists():
    st.error("No FAISS index found. Run `python ingest.py` first, "
             "then reload this page.")
    st.stop()

bot = load_bot()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Replay history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Retrieved context"):
                for i, s in enumerate(msg["sources"], start=1):
                    st.markdown(
                        f"**[{i}] {s['source']}** — chunk {s['chunk_id']} — "
                        f"relevance `{s['score']:.3f}`"
                    )
                    st.text(s["text"])
                    st.divider()

# Example prompts on a fresh session
if not st.session_state.messages:
    st.info("Try one of these:")
    cols = st.columns(3)
    examples = [
        "What is the bearing lubrication interval for the CP-200 pump?",
        "What does alarm code E-204 mean?",
        "What are the lockout/tagout steps before servicing the conveyor?",
    ]
    for col, ex in zip(cols, examples):
        if col.button(ex, use_container_width=True):
            st.session_state.pending = ex
            st.rerun()

question = st.chat_input("Ask about equipment, maintenance, or safety…")
if "pending" in st.session_state:
    question = st.session_state.pop("pending")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving and generating…"):
            start = time.time()
            result = bot.ask(question, k=top_k)
            elapsed = time.time() - start

        st.markdown(result["answer"])
        st.caption(f"Generated in {elapsed:.1f}s")

        if result["sources"]:
            with st.expander("Retrieved context"):
                for i, s in enumerate(result["sources"], start=1):
                    st.markdown(
                        f"**[{i}] {s['source']}** — chunk {s['chunk_id']} — "
                        f"relevance `{s['score']:.3f}`"
                    )
                    st.text(s["text"])
                    st.divider()

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
        }
    )
