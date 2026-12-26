"""
Knowledge ingestion  --  answers Question 3 of the assignment.

Pipeline:
    documents (.pdf / .txt / .md)
        -> raw text extraction
        -> structure-aware chunking
        -> sentence-transformer embeddings (384-dim, L2-normalised)
        -> FAISS IndexFlatIP  (inner product on normalised vectors == cosine)
        -> persisted to storage/

Why structure-aware chunking:
    A naive fixed-width character splitter cuts markdown tables in half. The
    orphaned rows keep their data but lose the header row that labels the
    columns and the section heading that says what the table is about. A row
    reading "| Mechanical seal inspection | Every 4000 operating hours |"
    stranded on its own is nearly indistinguishable, to a small LLM, from the
    row above it. That produced a confidently wrong answer during testing:
    asked for the bearing lubrication interval (2000 h), the model returned
    the seal inspection interval (4000 h).

    This version therefore:
      1. Tracks the markdown heading hierarchy and prefixes every chunk with
         a breadcrumb such as "[Section: 3. Routine Maintenance Schedule]".
      2. Detects table blocks and, whenever a table is split across a chunk
         boundary, repeats the header row and separator at the top of the
         continuation chunk.
      3. Never breaks in the middle of a table row.

    Plain .txt and .pdf files have no such structure, so they fall back to
    the original overlapping character splitter.

Run:
    python ingest.py
"""

import pickle
import re
import sys

import faiss
from sentence_transformers import SentenceTransformer

import config


# ---------------------------------------------------------------------------
# 1. Text extraction
# ---------------------------------------------------------------------------
def extract_text(path):
    """Return the plain text content of a single document."""
    suffix = path.suffix.lower()

    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n".join(pages)

    raise ValueError(f"Unsupported file type: {path.name}")


def clean_text(text):
    """Normalise line endings and collapse runs of blank lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------------------
# 2a. Generic chunking (for .txt and .pdf)
# ---------------------------------------------------------------------------
def chunk_text(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    """Split text into overlapping windows, preferring sentence boundaries."""
    if not text:
        return []

    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = min(start + size, length)

        if end < length:
            window = text[start:end]
            for marker in ("\n\n", ". ", "\n"):
                pos = window.rfind(marker)
                if pos > size * 0.5:
                    end = start + pos + len(marker)
                    break

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= length:
            break
        start = max(end - overlap, start + 1)

    return chunks


# ---------------------------------------------------------------------------
# 2b. Structure-aware chunking (for .md)
# ---------------------------------------------------------------------------
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
TABLE_SEP_RE = re.compile(r"^\|[\s:\-|]+\|\s*$")


def _breadcrumb(stack):
    """Render the heading stack as a single readable line."""
    return " > ".join(title for _, title in stack)


def chunk_markdown(text, size=config.CHUNK_SIZE):
    """
    Chunk markdown while preserving section headings and table headers.

    Returns a list of strings, each self-describing enough that a language
    model can interpret it without seeing its neighbours.
    """
    lines = text.split("\n")
    chunks = []

    heading_stack = []      # list of (level, title)
    table_header = []       # [header_row, separator_row] for the active table
    in_table = False

    buf = []
    buf_len = 0

    def flush():
        nonlocal buf, buf_len
        body = "\n".join(buf).strip()
        buf = []
        buf_len = 0
        if not body:
            return
        crumb = _breadcrumb(heading_stack)
        prefix = f"[Section: {crumb}]\n" if crumb else ""
        chunks.append(prefix + body)

    def start_new_buffer():
        """Seed a fresh buffer, repeating the table header if mid-table."""
        nonlocal buf, buf_len
        if in_table and table_header:
            buf = list(table_header)
            buf_len = sum(len(x) + 1 for x in table_header)
        else:
            buf = []
            buf_len = 0

    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        line = raw.strip()

        # --- heading -------------------------------------------------------
        m = HEADING_RE.match(line)
        if m:
            flush()
            level = len(m.group(1))
            title = m.group(2).strip()
            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, title))
            in_table = False
            table_header = []
            buf = [line]
            buf_len = len(line) + 1
            i += 1
            continue

        # --- start of a table ----------------------------------------------
        if (not in_table and line.startswith("|")
                and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1].strip())):
            header_row = line
            sep_row = lines[i + 1].strip()
            needed = len(header_row) + len(sep_row) + 2

            # Keep the whole header with at least one row in the same chunk.
            if buf_len + needed > size and buf:
                flush()
                buf, buf_len = [], 0

            in_table = True
            table_header = [header_row, sep_row]
            buf.extend(table_header)
            buf_len += needed
            i += 2
            continue

        # --- end of a table --------------------------------------------------
        if in_table and not line.startswith("|"):
            in_table = False
            table_header = []

        # --- ordinary line ---------------------------------------------------
        add = len(line) + 1
        if buf_len + add > size and buf:
            flush()
            start_new_buffer()

        buf.append(line)
        buf_len += add
        i += 1

    flush()
    return [c for c in chunks if c.strip()]


def chunk_document(text, suffix):
    """Dispatch to the right chunker for the file type."""
    if suffix == ".md":
        return chunk_markdown(text)
    return chunk_text(text)


# ---------------------------------------------------------------------------
# 3. Build the index
# ---------------------------------------------------------------------------
def build_index():
    files = sorted(
        p for p in config.DOCS_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in config.SUPPORTED_EXTENSIONS
    )

    if not files:
        print(f"No documents found in {config.DOCS_DIR}")
        print("Drop .pdf / .txt / .md files there and run this script again.")
        sys.exit(1)

    records = []
    for path in files:
        print(f"Reading  {path.name}")
        try:
            text = clean_text(extract_text(path))
        except Exception as exc:                      # noqa: BLE001
            print(f"  !! skipped ({exc})")
            continue

        pieces = chunk_document(text, path.suffix.lower())
        print(f"  -> {len(pieces)} chunks")
        for i, piece in enumerate(pieces):
            records.append(
                {
                    "text": piece,
                    "source": path.name,
                    "chunk_id": i,
                }
            )

    if not records:
        print("No text could be extracted from the documents.")
        sys.exit(1)

    print(f"\nTotal chunks: {len(records)}")
    print(f"Loading embedding model: {config.EMBEDDING_MODEL}")
    encoder = SentenceTransformer(config.EMBEDDING_MODEL)

    print("Encoding chunks ...")
    vectors = encoder.encode(
        [r["text"] for r in records],
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,          # required for cosine via IndexFlatIP
    ).astype("float32")

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    faiss.write_index(index, str(config.INDEX_PATH))
    with open(config.CHUNKS_PATH, "wb") as fh:
        pickle.dump(records, fh)

    print(f"\nIndex written to  {config.INDEX_PATH}")
    print(f"Chunks written to {config.CHUNKS_PATH}")
    print(f"Vectors: {index.ntotal}  |  Dimension: {vectors.shape[1]}")


if __name__ == "__main__":
    build_index()
