# SupportMate — Dell Laptop Troubleshooting Assistant (RAG)

A local, offline Retrieval-Augmented Generation (RAG) system that helps users troubleshoot common issues on **Dell XPS 13 (9350)** and **Dell Inspiron 15 (3520)** laptops — grounded entirely in real, official Dell documentation, running 100% on-device via Ollama.

---

## What This Project Does

A user selects their laptop model (XPS 13 or Inspiron 15), describes a problem in plain English (e.g., *"My WiFi isn't connecting"*), and the system:
1. Searches a local knowledge base built from real Dell manuals
2. Retrieves only the passages relevant to that exact laptop model
3. Generates a grounded, step-by-step answer using a local LLM
4. Cites the exact manual section/page the answer came from
5. Explicitly says "not covered" instead of guessing, when the documentation doesn't address the question

---

## Tech Stack (Final)

| Component | Technology |
|---|---|
| Embedding model | `nomic-embed-text` (via Ollama) |
| LLM | `qwen2.5:3b` (via Ollama) |
| Vector search | NumPy (cosine similarity, in-memory) |
| Vector persistence | Python `pickle` |
| UI | Streamlit |
| Language | Python 3.11 |
| Data source | Real Dell PDFs (XPS 13 9350 Owner's Manual, Inspiron 15 3520 Service Manual) |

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

---

## Project Structure

```
RAGProject/
├── docs/
│   ├── xps13/
│   │   ├── wifi_issues.md
│   │   ├── battery_issues.md
│   │   ├── display_issues.md
│   │   └── audio_issues.md
│   └── inspiron15/
│       ├── wifi_issues.md
│       ├── battery_issues.md
│       ├── display_issues.md
│       └── audio_issues.md
├── load_docs.py          # Loads, chunks, and tags documents with model/category metadata
├── rag_pipeline.py       # Embeds chunks, builds vector store, retrieves + generates answers
├── app.py                # Streamlit UI
├── requirements.txt
├── chroma_db/             # Auto-created — stores the saved vector_store.pkl (gitignored)
└── README.md
```

---

## How It Works (Architecture Summary)

```
docs/*.md  →  load_docs.py (chunk + tag metadata)
           →  rag_pipeline.py: ollama.embeddings() per chunk
           →  NumPy matrix (all chunk vectors, normalized)
           →  saved to chroma_db/vector_store.pkl

User question  →  ollama.embeddings() on the question
               →  NumPy cosine similarity search (filtered by selected model)
               →  top-3 relevant chunks retrieved
               →  inserted into grounding prompt template
               →  ollama.generate() produces the final answer
               →  citations displayed alongside the answer
```

All communication happens over `localhost:11434` (Ollama's local API) — no internet calls, no external API costs, no data leaves the machine.

---

## Setup & Running Locally

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd RAGProject

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Ollama (https://ollama.ai) and pull the required models
ollama pull nomic-embed-text
ollama pull qwen2.5:3b

# 5. Run the app
streamlit run app.py
```

Opens at `http://localhost:8501`.

---

## Known Limitations (Disclosed Honestly)

- **Scope:** Only WiFi, battery, display, and audio issues, for two specific laptop models.
- **Data depth:** Grounded only in what the official manuals actually contain — some common consumer questions (e.g., exact Windows Settings navigation) fall outside the manuals' scope, and the system is designed to say so rather than guess.
- **No conversation memory:** Each question is answered independently (no multi-turn context yet).
- **No formal evaluation suite:** Answer quality has been spot-checked manually, not measured with retrieval/generation metrics (recall@k, hallucination rate, etc.) — listed as future work.
- **Pickle-based persistence:** Vector store uses Python's `pickle` format, which is fine for local, self-generated files but would need to be replaced (e.g., with `numpy.save` + JSON) if ever loading untrusted data.

---

## Future Improvements
- Expand to additional Dell models using the existing metadata-filtering architecture
- Add multi-turn conversational memory
- Build a formal evaluation suite (retrieval recall, citation accuracy, hallucination rate)
- Add a safety classification layer (safe / caution / contact-support) for more complex hardware issues
- Replace pickle persistence with a safer serialization format

---

## Author
Khushi — DataOps/AI Intern, ProductSquads. Built as an internship proof-of-concept demonstrating RAG architecture end-to-end: document processing, embeddings, vector retrieval, grounded generation, and metadata-based multi-model filtering.
