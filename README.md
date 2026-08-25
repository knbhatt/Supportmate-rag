# SupportMate — Dell Laptop Troubleshooting Assistant (RAG)

A local, offline Retrieval-Augmented Generation (RAG) system that helps users troubleshoot common issues on **Dell XPS 13 (9350)** and **Dell Inspiron 15 (3520)** laptops — grounded entirely in real, official Dell documentation, running 100% on-device via Ollama.

---

## What This Project Does

A user selects their laptop model (XPS 13 9350 or Inspiron 15 3520) in the sidebar, describes a problem in plain English (e.g., *"My WiFi isn't connecting"*), and the system:
1. Searches a local knowledge base built from real Dell manuals
2. Retrieves only the passages relevant to that exact laptop model
3. Applies a safety check (`safe` / `caution` / `contact-support`)
4. Generates a grounded, step-by-step answer using a local LLM (streamed token-by-token)
5. Cites the exact manual chapter / section / page from chunk metadata (not LLM guesswork)
6. Explicitly says "not covered" instead of guessing, when the documentation doesn't address the question
7. Shows retrieval confidence, and logs every search decision for evaluation

---

## Current Features (What You See in the App)

| Feature | Where | What it does |
|---|---|---|
| Laptop model selector | Sidebar dropdown | Filters retrieval to XPS 13 9350 **or** Inspiron 15 3520 only |
| Newest conversation first | Main panel | Each Q has its A directly underneath; latest turn is on top |
| Streaming answers | Main panel | Tokens appear as Ollama generates them |
| Safety badge | Under each answer | Green / yellow / red: `safe`, `caution`, or `contact-support` |
| Best-match score | Caption under answer | Cosine similarity of the top chunk vs `RELEVANCE_THRESHOLD` (0.55) |
| Page-level citations | Sources box | Manual title, chapter, section, page from metadata + similarity score |
| Retrieval log expander | Under answer | Query, selected model, top-3 chunk ids, scores, kept/dropped, decision |
| Clear Cache & Rebuild Index | Sidebar button | Deletes `vectors.npy`, `docs.json`, and `index_meta.json` (then re-embeds). Does not wipe `retrieval_log.jsonl`. |
| Short chat memory | Prompt | Last **2** Q/A turns are passed into the next prompt for follow-ups |

---

## Tech Stack (Final)

| Component | Technology |
|---|---|
| Embedding model | `nomic-embed-text` (via Ollama) |
| LLM | `qwen2.5:3b` (via Ollama) |
| Vector search | NumPy (cosine similarity, in-memory) |
| Vector persistence | `vectors.npy` + `docs.json` + `index_meta.json` (not pickle) |
| UI | Streamlit |
| Language | Python 3.11–3.14 (3.14 needs the pinned NumPy/Streamlit versions below) |
| Data source | Real Dell PDFs (XPS 13 9350 Owner's Manual, Inspiron 15 3520 Service Manual) |
| Dependencies | `numpy>=2.3.2`, `streamlit>=1.52.0`, `ollama>=0.4.0` only |

**No LangChain. No ChromaDB.** Both were in the original architecture and were deliberately removed — see below for exactly why.

---

## Project Journey: What We Tried, What Broke, What We Learned

This project went through several real architecture changes during development. Documenting this honestly, because the debugging process is as much a demonstration of engineering skill as the final result.

### Attempt 1: LangChain + ChromaDB + sentence-transformers (Original Plan)
The initial architecture followed the "standard" RAG tutorial stack: LangChain for orchestration, ChromaDB for the vector store, and `sentence-transformers` (HuggingFace) for embeddings.

**What went wrong:**
- `sentence-transformers` depends on `torch`, which failed to load on Windows with:
  `OSError: [WinError 126] The specified module could not be found. Error loading "torch\lib\c10.dll"`
  Root cause: missing Microsoft Visual C++ Redistributable, a common Windows-only PyTorch issue.
- Newer LangChain versions (1.x) restructured their package layout. Imports like `langchain.document_loaders`, `langchain.embeddings`, and `langchain.prompts` no longer worked as documented in most tutorials — they had moved to `langchain_community` and `langchain_core`, and `RetrievalQA` was deprecated entirely in favor of `create_retrieval_chain`.
- Even after fixing imports, importing `langchain_classic.chains.combine_documents` **unconditionally** pulled in `langchain_text_splitters → sentence_transformers → transformers → torch` — reintroducing the exact DLL crash, even though we never explicitly used `sentence-transformers` ourselves.
- Finally, ChromaDB itself failed separately with:
  `ImportError: DLL load failed while importing chromadb_rust_bindings`
  Root cause: the Python environment was running **Python 3.14**, a version too new for ChromaDB's compiled Rust bindings to have prebuilt wheels for yet.

**Conclusion:** These were not code bugs — they were **fragile, version-sensitive dependency chains** common to LangChain and ChromaDB on Windows, compounded by running a bleeding-edge Python version. Multiple hours were spent patching imports one at a time before recognizing the pattern.

### Attempt 2: Drop LangChain and ChromaDB Entirely (Final, Working Architecture)
Instead of continuing to chase version mismatches, the pipeline was rebuilt using only two lightweight, stable dependencies:
- **`ollama`** (official Python client) — for both embeddings (`nomic-embed-text`) and generation (`qwen2.5:3b`), talking to the locally-running Ollama server over `localhost:11434`
- **`numpy`** — for storing embedding vectors as a 2D matrix and computing cosine similarity via a single matrix multiplication, replacing ChromaDB's vector search entirely

This is **architecturally identical RAG** — same retrieval, same grounding, same citation mechanism — just without the fragile middleman libraries. It's also faster to embed (parallelized via `ThreadPoolExecutor`) and has zero native/compiled dependency issues.

**Key lesson documented for the project report:** RAG is a *technique* (retrieve → augment → generate), not a specific library. LangChain and ChromaDB are conveniences, not requirements — and for a Windows-based PoC under time pressure, hand-rolling the pipeline was more reliable than debugging dependency chains.

### Data Accuracy Correction
The knowledge base initially used AI-generated (synthetic) troubleshooting content with plausible-but-fabricated citations (e.g., invented page numbers and section names). After cross-checking a citation against the real Dell manual and finding it didn't match, the entire knowledge base was rebuilt using content **extracted and verified directly from the official Dell PDFs**:
- `xps-13-9350-owners-manual-en-us.pdf`
- `inspiron-3520-sm-en-us.pdf`

Every citation in the current `docs/` folder references a real, verifiable page and section. Where the real manuals don't cover a topic (e.g., exact WiFi hotkey combinations, which are icons on a capacitive touch panel not listed in text), the documentation explicitly says so — training the RAG system to say "not covered" instead of hallucinating.

**Live retrieval corpus = `docs/` only** (four issue guides per model under `docs/xps13/` and `docs/inspiron15/`). The project guide is this root **`README.md`**. Official source titles and Dell Support links are listed in `docs/SOURCES.md`.

---

## Project Structure

```
RAGProject/
├── docs/
│   ├── xps13/
│   │   ├── xps13_wifi_issues.md
│   │   ├── xps13_battery_issues.md
│   │   ├── xps13_display_issues.md
│   │   └── xps13_audio_issues.md
│   ├── inspiron15/
│   │   ├── inspiron15_wifi_issues.md
│   │   ├── inspiron15_battery_issues.md
│   │   ├── inspiron15_display_issues.md
│   │   └── inspiron15_audio_issues.md
│   └── SOURCES.md         # Official Dell manual titles + support URLs
├── files/                 # Optional old QUICKSTART.md checklist only — not loaded; not the project guide
├── load_docs.py          # Loads, chunks, tags model/category/page metadata + corpus fingerprint
├── rag_pipeline.py       # Embeddings, NumPy search, safety, prompt, Ollama generation
├── app.py                # Streamlit UI (model selector, streaming, scores, citations, log)
├── test_retrieval.py     # Automated retrieval / citation / refusal evaluation
├── eval_results.json     # Written by test_retrieval.py (recorded metrics)
├── requirements.txt      # numpy, streamlit, ollama only
├── chroma_db/            # Auto-created, gitignored:
│   ├── vectors.npy       # Embedding matrix
│   ├── docs.json         # Chunk text + metadata
│   ├── index_meta.json   # Fingerprint of corpus + embed/chunk settings
│   └── retrieval_log.jsonl  # One JSON line per query (audit trail)
└── README.md             # ← Project guide (architecture, setup, features, evaluation)
```

---

## How It Works (End-to-End Query Path)

```
STARTUP
  docs/*.md  →  load_docs.py (chunk + tag metadata: model, category, chapter, page, section)
             →  rag_pipeline.py: ollama.embeddings() per chunk
             →  NumPy matrix (all chunk vectors, L2-normalized)
             →  chroma_db/vectors.npy + docs.json
             →  index_meta.json fingerprint (rebuild if docs/settings change)

EACH QUESTION (user clicks Get Help)
  selected model from sidebar  →  rag.build_qa_chain(model_filter=...)
  user question
    →  classify_safety()                    # safe / caution / contact-support
    →  ollama.embeddings() on the question
    →  NumPy cosine similarity (only that model's chunks)
    →  take top_k=3, drop any chunk below RELEVANCE_THRESHOLD=0.55
    →  if contact-support OR no strong chunks → refuse (no LLM call)
    →  else build SYSTEM_PROMPT with kept chunks + last 2 chat turns
    →  ollama.generate(stream=True, options=OLLAMA_OPTIONS)
    →  UI shows answer, safety badge, score, page citations, retrieval log
    →  append decision to chroma_db/retrieval_log.jsonl
```

All communication happens over `localhost:11434` (Ollama's local API) — no internet calls, no external API costs, no data leaves the machine.

---

## Setup & Running Locally

```bash
# 1. Clone the repo
git clone https://github.com/knbhatt/Supportmate-rag.git
cd Supportmate-rag

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt
# If NumPy still tries to compile from source on Python 3.14:
#   pip install --only-binary=:all: "numpy>=2.3.2"

# 4. Install Ollama (https://ollama.ai) and pull the required models
ollama pull nomic-embed-text
ollama pull qwen2.5:3b

# 5. Run the app
streamlit run app.py

# 6. (Optional) Record retrieval / citation / refusal metrics
python test_retrieval.py
```

Opens at `http://localhost:8501`.

**First run after pulling code changes:** use the sidebar **Clear Cache & Rebuild Index** once so the index picks up new page metadata and model tags.

---

## Retrieval Settings (Search Time)

These apply in `rag_pipeline.py` when finding manual chunks — **before** the LLM writes.

| Setting | Value | Why |
|---|---|---|
| `CHUNK_SIZE` | 2000 characters | One troubleshooting section / procedure stays in a single chunk |
| `CHUNK_OVERLAP` | 200 characters | Steps on a chunk boundary are not split away from their context |
| `TOP_K` | **3** | How many nearest chunks to consider; still fits a 2048-token context window |
| `RELEVANCE_THRESHOLD` | **0.55** | Refuse if the best hit is weak. **Every** kept chunk must also beat 0.55 |

**Important:** `TOP_K = 3` (retrieval) is **not** the same as Ollama's generation `"top_k": 20` below.

Each query is logged with: query text, selected model, chunk ids, similarity scores, `kept` true/false, and the threshold decision (`answer` / `refuse_low_score` / `refuse_safety`).

---

## Generation Settings (Answer Time)

These are passed into `ollama.generate()` in `rag_pipeline.py` — they do **not** affect search.

**`OLLAMA_OPTIONS` dict:**

| Setting | Value | Why |
|---|---|---|
| `temperature` | 0.2 | Low creativity — stick close to the manual wording |
| `top_k` | 20 | At each word, only consider the 20 most likely next tokens |
| `top_p` | 0.8 | Nucleus sampling — take tokens whose probabilities sum to ~80% |
| `num_predict` | 320 | Cap answer length (keeps CPU responses closer to ~1 min instead of many minutes) |
| `num_ctx` | 2048 | Context window for prompt + docs + short history |
| `repeat_penalty` | 1.1 | Mildly discourage looping the same phrase |
| `num_thread` | CPU count | Use available cores for local inference |

**Separate argument (not inside `OLLAMA_OPTIONS`):**

| Setting | Value | Why |
|---|---|---|
| `keep_alive` | `30m` (`OLLAMA_KEEP_ALIVE`) | Keep the LLM loaded so the next question is not a cold start |

Answers are **streamed** (`stream=True` via `stream_tokens()`) so the UI updates while tokens arrive. The system prompt also asks for numbered steps under ~180 words.

---

## Safety Classification

Implemented as keyword rules in `classify_safety()` (`rag_pipeline.py`) — not a trained ML model.

| Level | Meaning | Behavior |
|---|---|---|
| `safe` | Ordinary troubleshooting phrasing | Answer from retrieved docs |
| `caution` | Battery / power / heat-related wording | Answer, but UI shows a yellow caution badge |
| `contact-support` | Upgrade, open chassis, OS install, fire, water damage, etc. | **Refuse** — do not call the LLM; direct user to Dell Support |

---

## Evaluation

```bash
python test_retrieval.py
```

This run is retrieval-only (needs Ollama embeddings, not the LLM) and records:

- cross-model isolation (XPS vs Inspiron never mix)
- recall@3
- citation accuracy (page + chapter from metadata)
- refusal accuracy

Output: console summary + `eval_results.json`.

Latest recorded metrics (example run): **100%** isolation, recall@3, citation accuracy, and refusal accuracy.

To also call the generator: `RUN_LLM_TESTS=1 python test_retrieval.py` (PowerShell: `$env:RUN_LLM_TESTS=1`).

---

## Known Limitations (Disclosed Honestly)

- **Scope:** Only WiFi, battery, display, and audio issues, for two specific laptop models.
- **Data depth:** Grounded only in what the official manuals actually contain — some common consumer questions (e.g., exact Windows Settings navigation, general “PC is slow”) fall outside the manuals' scope, and the system is designed to say so rather than guess.
- **Conversation memory is short:** Only the last two Q/A turns are passed back to the LLM (enough for follow-ups, not a long support ticket).
- **Evaluation is retrieval-first:** `python test_retrieval.py` measures isolation, recall@3, safety labels, and citations. Full LLM generation checks are optional (`RUN_LLM_TESTS=1`) because they are slow on CPU.
- **Safety layer is keyword-based:** It catches obvious repair/upgrade/danger phrasing, not a trained classifier.
- **PDFs are not in the repo:** Citations point at official Dell manuals listed in `docs/SOURCES.md`; Dell copyright keeps the binaries out of git.
- **CPU generation speed:** Even with `num_predict=320` and streaming, a cold 3B model on CPU can still take tens of seconds for the first answer.

---

## Future Improvements

**Addressed from the Level 1 review (24 Aug 2026) and later polish:**
- `requirements.txt` contains only `numpy`, `streamlit`, and `ollama` (no LangChain/Chroma)
- Streamlit laptop-model selector wired into metadata-filtered retrieval
- Per-chunk relevance threshold (not only the best hit)
- Page/section stored as chunk metadata and returned as citations
- Automated evaluation with recorded metrics (`test_retrieval.py` → `eval_results.json`)
- Index fingerprint in `index_meta.json`; stale corpus/settings force a rebuild
- Rebuild button deletes the persisted index instead of reloading it
- Live corpus is `docs/` only; project documentation lives in the root `README.md`
- UI copy matches official-manual corpus
- Streaming generation + shorter `num_predict` for usable local latency
- Newest-first conversation layout (answer directly under its question)
- Safety badges + retrieval score + retrieval log in the UI
- Short multi-turn memory (last 2 turns)

**Still open:**
- Expand to additional Dell models using the existing metadata-filtering architecture
- Hybrid search / reranking for harder queries
- Trained safety classifier instead of keyword rules
- Production deployment (FastAPI + a real vector DB)

---

## Author

Khushi — DataOps/AI Intern, ProductSquads. Built as an internship proof-of-concept demonstrating RAG architecture end-to-end: document processing, embeddings, vector retrieval, grounded generation, and metadata-based multi-model filtering.
