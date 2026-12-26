# AI-Powered Industrial Chatbot Using Hugging Face Large Language Models

A Retrieval-Augmented Generation (RAG) chatbot that answers maintenance,
safety and equipment questions strictly from a corpus of industrial
documentation. Runs entirely locally on CPU.

---

## Architecture (Question 1)

```
                          ┌─────────────────────────┐
                          │   docs/                 │
                          │   .pdf  .txt  .md       │
                          └────────────┬────────────┘
                                       │
                             ingest.py │  extract → clean
                                       ▼
                          ┌─────────────────────────┐
                          │  Overlapping chunks     │
                          │  700 chars / 120 overlap│
                          └────────────┬────────────┘
                                       │
                          all-MiniLM-L6-v2 (384-dim)
                                       ▼
                          ┌─────────────────────────┐
                          │  FAISS IndexFlatIP      │
                          │  storage/faiss.index    │
                          │  storage/chunks.pkl     │
                          └────────────┬────────────┘
                                       │
   ┌───────────────┐                   │  OFFLINE (build once)
   │  User query   │═══════════════════╪═══════════════════════
   └───────┬───────┘                   │  ONLINE (per question)
           │                           │
           │  encode query             │
           ▼                           ▼
   ┌─────────────────────────────────────────────┐
   │  retriever.py — cosine top-k search         │
   │  drops chunks below MIN_SCORE = 0.20        │
   └────────────────────┬────────────────────────┘
                        │ top-4 chunks + source labels
                        ▼
   ┌─────────────────────────────────────────────┐
   │  rag_pipeline.py — prompt engineering       │
   │  SYSTEM_PROMPT: answer only from CONTEXT,   │
   │  cite sources, refuse if absent             │
   └────────────────────┬────────────────────────┘
                        │
                        ▼
   ┌─────────────────────────────────────────────┐
   │  llm.py — Qwen2.5-1.5B-Instruct (CPU)       │
   └────────────────────┬────────────────────────┘
                        │ grounded answer + citations
                        ▼
   ┌──────────────────────┬──────────────────────┐
   │  app.py (Streamlit)  │  cli.py (terminal)   │
   └──────────────────────┴──────────────────────┘
```

---

## Model Selection (Question 2)

| Component | Model | Why |
|---|---|---|
| Generator | `Qwen/Qwen2.5-1.5B-Instruct` | Apache-2.0 licence (safe for commercial/industrial use), instruction-tuned so it obeys the "answer only from context" constraint, ~6 GB RAM at float32 so it runs on a plant workstation with no GPU, 32k context window fits multiple retrieved chunks |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` | 80 MB, 384-dim, ~14k sentences/sec on CPU, strong performance on semantic retrieval benchmarks relative to its size |
| Vector store | FAISS `IndexFlatIP` | Exact search — no recall loss from approximation, which matters when a missed chunk means a missed safety warning. Corpus size here is small enough that exact search is instant |

Rejected alternatives and why: encoder-only extractive QA models (e.g. BERT
SQuAD) cannot synthesise across chunks or produce procedural answers; 7B+
models exceed comfortable CPU inference latency; API-hosted models introduce
a dependency on external connectivity, which plant networks often forbid.

---

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Build the knowledge index (reads everything in docs/)
python ingest.py

# 4a. Run the web interface
streamlit run app.py
#     then open http://localhost:8501

# 4b. Or run the CLI
python cli.py
```

First run downloads roughly 3.2 GB of model weights from Hugging Face. They
are cached in `~/.cache/huggingface` and reused afterwards.

---

## Adding your own documents

Drop `.pdf`, `.txt`, or `.md` files into `docs/` and re-run:

```bash
python ingest.py
```

The index is rebuilt from scratch each time, so removing a file from `docs/`
also removes it from the chatbot's knowledge.

---

## Project structure

```
AI_Industrial_Chatbot_Ajay/
├── config.py              All tunable parameters
├── ingest.py              Q3 — extract, chunk, embed, index
├── retriever.py           Dense retrieval over FAISS
├── llm.py                 Q2 — Hugging Face model wrapper
├── rag_pipeline.py        Q4 + Q5 — prompts and QA pipeline
├── app.py                 Q6 — Streamlit web UI
├── cli.py                 Q6 — command-line UI
├── requirements.txt
├── docs/                  Sample industrial documents
│   ├── centrifugal_pump_manual.md
│   ├── plc_safety_guidelines.md
│   └── conveyor_system_spec.md
└── storage/               Generated index (created by ingest.py)
```

---

## Sample questions to demonstrate

Grounded, single-document:
- What is the bearing lubrication interval for the CP-200 pump?
- What torque is specified for the casing cover bolts?
- What does alarm code E-204 mean?
- What is the maximum idler skew when tracking the CB-1200 belt?

Grounded, requires retrieval across documents:
- What are the lockout steps before servicing the conveyor drive?
- How long must I wait for VFD capacitors to discharge?

Out-of-scope (demonstrates hallucination refusal):
- What is the warranty period on the CP-200 pump?
- Who is the plant manager?

The last two should return: *"That information is not present in the provided
documents."*

---

## Tuning

If generation is too slow on your machine, change one line in `config.py`:

```python
LLM_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
```

Other useful knobs in `config.py`: `CHUNK_SIZE`, `TOP_K`, `MIN_SCORE`,
`MAX_NEW_TOKENS`, `TEMPERATURE`.
