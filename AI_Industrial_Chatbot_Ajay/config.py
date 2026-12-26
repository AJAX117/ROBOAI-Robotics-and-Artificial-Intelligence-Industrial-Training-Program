"""
Central configuration for the AI-Powered Industrial Chatbot.

Every tunable parameter lives here so the rest of the codebase never
hard-codes a path or a model name.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"          # put your industrial documents here
STORAGE_DIR = BASE_DIR / "storage"    # generated artifacts (index + chunks)

INDEX_PATH = STORAGE_DIR / "faiss.index"
CHUNKS_PATH = STORAGE_DIR / "chunks.pkl"

STORAGE_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
# Sentence embedding model used to vectorise chunks and queries.
# 80 MB, 384-dim output, runs comfortably on CPU.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Generator LLM.
# Qwen2.5-0.5B-Instruct: Apache-2.0, ~1 GB download, ~2 GB RAM in float32.
# Chosen for CPU-only deployment where response latency matters more than
# maximum answer quality.
#
# If you have 16 GB+ RAM and can tolerate slower answers, switching this to
# "Qwen/Qwen2.5-1.5B-Instruct" gives noticeably better instruction-following,
# especially for refusing out-of-scope questions. No other code changes needed.
LLM_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"

# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------
# NOTE: changing either of these requires re-running `python ingest.py`,
# because the FAISS index is built from them.
CHUNK_SIZE = 700       # characters per chunk
CHUNK_OVERLAP = 120    # characters shared between consecutive chunks

# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------
TOP_K = 3                    # number of chunks fed to the LLM
                             # fewer chunks = shorter prompt = faster generation
MIN_SCORE = 0.20             # cosine similarity floor; below this we treat
                             # the question as out-of-scope and skip the LLM

# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------
# Generation time scales roughly linearly with MAX_NEW_TOKENS, so this is the
# single most effective latency knob. 160 is ample for short factual lookups.
MAX_NEW_TOKENS = 160
TEMPERATURE = 0.2            # low = factual, deterministic answers
TOP_P = 0.9

# Supported document extensions
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}
