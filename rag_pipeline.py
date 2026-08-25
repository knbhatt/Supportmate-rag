"""
RAG (Retrieval-Augmented Generation) pipeline for Dell Laptop Troubleshooting

Lightweight implementation using ONLY the `ollama` package (for embeddings +
generation) and `numpy` (for vector similarity search). No LangChain, no
ChromaDB. This avoids the torch/DLL and Rust-binding compatibility issues
those packages introduce on some Windows + Python version combinations.

Architecturally this is unchanged from the original design: documents are
still chunked, embedded, stored as vectors, retrieved by similarity, filtered
by model metadata, and used to ground the LLM's answer.
"""

import os
import sys
import json
from datetime import datetime, timezone
import numpy as np
import ollama
from concurrent.futures import ThreadPoolExecutor, as_completed

from load_docs import (
    SimpleDocument,
    MODEL_XPS13,
    MODEL_INSPIRON15,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    INDEX_SCHEMA_VERSION,
    compute_corpus_fingerprint,
)

# Ensure UTF-8 output on Windows consoles to prevent UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


SYSTEM_PROMPT = """You are a Dell laptop troubleshooting assistant.

CRITICAL RULES:
1. ONLY use the provided documentation context to answer questions.
2. Give numbered troubleshooting steps. Keep the answer under 180 words.
3. Cite the source document at the end of your answer.
4. If information is missing from documentation, explicitly state that. Never invent steps.
5. For hardware repairs or OS installations, direct the user to Dell Support.

{history_block}Documentation:
{context}

Question: {question}

Troubleshooting Steps:"""

# Speed-first generation options.
# 1024 predicted tokens on a CPU 3B model is ~5-6 minutes. 320 tokens is ~1 min
# and is enough for a short step-by-step answer.
_CPU_COUNT = os.cpu_count() or 4
OLLAMA_OPTIONS = {
    "num_predict": 320,
    "num_ctx": 2048,
    "temperature": 0.2,
    "top_k": 20,
    "top_p": 0.8,
    "repeat_penalty": 1.1,
    "num_thread": _CPU_COUNT,
}

# Keep the LLM loaded in memory so the next question does not pay a cold-start cost
OLLAMA_KEEP_ALIVE = "30m"

# Retrieval calibration (justified in README):
# - TOP_K=3: enough context for a troubleshooting procedure, still inside 2048 tokens
# - RELEVANCE_THRESHOLD=0.55: refuse weak matches; EVERY returned chunk must beat this
#   (not only the best one), so a strong first hit cannot drag in unrelated extras
TOP_K = 3
RELEVANCE_THRESHOLD = 0.55

# Keywords that raise the safety classification of a query
_CONTACT_SUPPORT_KEYWORDS = (
    "upgrade ram", "upgrade my ram", "upgrade ssd", "open the laptop", "open my laptop",
    "disassemble", "solder", "replace the keyboard", "cracked screen",
    "water damage", "catches fire", "on fire", "swollen battery",
    "install linux", "overclock", "custom bios",
)
_CAUTION_KEYWORDS = (
    "battery", "charg", "adapter", "overheat", "hot", "fan",
    "won't turn on", "wont turn on", "power", "flea power",
)


def classify_safety(query: str) -> str:
    """Return 'safe', 'caution', or 'contact-support' for a user query."""
    q = (query or "").lower()
    if any(k in q for k in _CONTACT_SUPPORT_KEYWORDS):
        return "contact-support"
    if any(k in q for k in _CAUTION_KEYWORDS):
        return "caution"
    return "safe"


def _format_history(chat_history, max_turns=2):
    """Turn recent Q/A pairs into a short prompt block for multi-turn memory."""
    if not chat_history:
        return ""
    recent = chat_history[-max_turns:]
    lines = ["Previous conversation (use only for context; still ground the new answer in the documentation):"]
    for turn in recent:
        question = str(turn.get("question", "")).strip()
        answer = str(turn.get("answer", "")).strip()[:400]
        if question:
            lines.append(f"User: {question}")
        if answer:
            lines.append(f"Assistant: {answer}")
    return "\n".join(lines) + "\n\n"


class SimpleVectorStore:
    """
    Optimized in-memory vector store using pre-normalized 2D NumPy array matrix
    for fast single-pass cosine similarity calculation.
    Replaces ChromaDB — no compiled/Rust dependencies required.

    Persistence is numpy .npy (vectors) + JSON (documents), not pickle.
    """

    def __init__(self):
        self.vectors = None  # 2D numpy array of shape (N, D), pre-normalized
        self.docs = []       # list of SimpleDocument (page_content + metadata)

    def add(self, doc, embedding):
        vec = np.array(embedding, dtype=np.float32)
        norm = np.linalg.norm(vec) + 1e-8
        norm_vec = (vec / norm).reshape(1, -1)

        if self.vectors is None:
            self.vectors = norm_vec
        else:
            self.vectors = np.vstack([self.vectors, norm_vec])
        self.docs.append(doc)

    def similarity_search_with_scores(self, query_embedding, k=3, model_filter=None, min_score=None):
        """Return [(score, doc), ...] ranked high-to-low, optionally dropping weak chunks."""
        if self.vectors is None or len(self.docs) == 0:
            return []

        q = np.array(query_embedding, dtype=np.float32)
        q_norm = q / (np.linalg.norm(q) + 1e-8)
        scores = np.dot(self.vectors, q_norm)

        if model_filter:
            valid_indices = [
                i for i, doc in enumerate(self.docs)
                if doc.metadata.get("model") == model_filter
            ]
        else:
            valid_indices = list(range(len(self.docs)))

        if not valid_indices:
            return []

        scored = [(float(scores[i]), self.docs[i]) for i in valid_indices]
        scored.sort(key=lambda x: x[0], reverse=True)
        top = scored[:k]
        if min_score is not None:
            top = [(score, doc) for score, doc in top if score >= min_score]
        return top

    def similarity_search(self, query_embedding, k=3, model_filter=None, min_score=None):
        ranked = self.similarity_search_with_scores(
            query_embedding, k=k, model_filter=model_filter, min_score=min_score
        )
        return [doc for _, doc in ranked]

    def get_best_score(self, query_embedding, model_filter=None):
        """Return the highest similarity score for a query (used for thresholding)."""
        if self.vectors is None or len(self.docs) == 0:
            return 0.0

        q = np.array(query_embedding, dtype=np.float32)
        q_norm = q / (np.linalg.norm(q) + 1e-8)
        scores = np.dot(self.vectors, q_norm)

        if model_filter:
            valid_indices = [
                i for i, doc in enumerate(self.docs)
                if doc.metadata.get("model") == model_filter
            ]
            if not valid_indices:
                return 0.0
            return float(max(scores[i] for i in valid_indices))
        else:
            return float(max(scores)) if len(scores) > 0 else 0.0

    def save(self, vectors_path, docs_path):
        np.save(vectors_path, self.vectors)
        payload = [
            {"page_content": doc.page_content, "metadata": doc.metadata}
            for doc in self.docs
        ]
        with open(docs_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

    def load(self, vectors_path, docs_path):
        self.vectors = np.load(vectors_path)
        with open(docs_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        self.docs = [
            SimpleDocument(item["page_content"], item.get("metadata") or {})
            for item in payload
        ]

    def load_legacy_pickle(self, pickle_path):
        """One-time migration from the old pickle store."""
        import pickle
        with open(pickle_path, "rb") as f:
            data = pickle.load(f)
        self.vectors = data["vectors"]
        self.docs = data["docs"]


class DellRAG:
    """
    Retrieval-Augmented Generation system for Dell laptop troubleshooting.
    Supports multiple models (e.g. XPS 13, Inspiron 15) via metadata filtering.
    """

    EMBED_MODEL = "nomic-embed-text"
    LLM_MODEL = "qwen2.5:3b"

    def __init__(self, persist_dir="./chroma_db"):
        print("Initializing RAG System...")
        self.persist_dir = persist_dir
        self.vectors_file = os.path.join(persist_dir, "vectors.npy")
        self.docs_file = os.path.join(persist_dir, "docs.json")
        self.meta_file = os.path.join(persist_dir, "index_meta.json")
        self.log_file = os.path.join(persist_dir, "retrieval_log.jsonl")
        self.legacy_pickle = os.path.join(persist_dir, "vector_store.pkl")
        self.saved_fingerprint = None

        self.vectorstore = SimpleVectorStore()
        self.model_filter = None

        print(f"  Embedding model: {self.EMBED_MODEL} (via Ollama)")
        print(f"  LLM: {self.LLM_MODEL} (via Ollama)")
        print(f"  Relevance threshold: {RELEVANCE_THRESHOLD} (every retrieved chunk must beat this)")
        print(f"  top_k: {TOP_K}")
        print("[OK] RAG System initialized\n")

    def _embed(self, text):
        """Get an embedding vector for a piece of text via Ollama."""
        response = ollama.embeddings(model=self.EMBED_MODEL, prompt=text)
        return response["embedding"]

    def build_vector_db(self, chunks, max_workers=8):
        """Embed all chunks in parallel using thread pool and store in vector store."""
        print(f"Building vector database ({len(chunks)} chunks, using {max_workers} threads)...")

        embeddings = [None] * len(chunks)

        def embed_worker(item):
            idx, chunk = item
            return idx, self._embed(chunk.page_content)

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(embed_worker, (i, chunk)) for i, chunk in enumerate(chunks)]
            completed = 0
            for future in as_completed(futures):
                idx, emb = future.result()
                embeddings[idx] = emb
                completed += 1
                if completed % 20 == 0 or completed == len(chunks):
                    print(f"  Embedded {completed}/{len(chunks)} chunks...")

        # Add pre-computed embeddings to vectorstore
        self.vectorstore = SimpleVectorStore()
        for chunk, emb in zip(chunks, embeddings):
            self.vectorstore.add(chunk, emb)

        os.makedirs(self.persist_dir, exist_ok=True)
        self.vectorstore.save(self.vectors_file, self.docs_file)
        self._write_index_meta(len(chunks))

        print(f"[OK] Vector database created with {len(chunks)} chunks")
        print(f"  Saved to: {self.vectors_file} + {self.docs_file}\n")

    def build_qa_chain(self, model_filter=None):
        """Configure retrieval filtering (e.g. restrict to one laptop model)."""
        self.model_filter = model_filter
        print("[OK] QA chain ready\n")

    def _write_index_meta(self, chunk_count):
        fingerprint = compute_corpus_fingerprint(embed_model=self.EMBED_MODEL)
        payload = {
            "fingerprint": fingerprint,
            "embed_model": self.EMBED_MODEL,
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
            "schema_version": INDEX_SCHEMA_VERSION,
            "chunk_count": chunk_count,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        with open(self.meta_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        self.saved_fingerprint = fingerprint

    def _load_index_meta(self):
        if not os.path.exists(self.meta_file):
            self.saved_fingerprint = None
            return None
        with open(self.meta_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        self.saved_fingerprint = payload.get("fingerprint")
        return payload

    def fingerprint_matches(self):
        expected = compute_corpus_fingerprint(embed_model=self.EMBED_MODEL)
        return bool(self.saved_fingerprint) and self.saved_fingerprint == expected

    def _citations(self, ranked_docs):
        """Build citations from structured metadata (page/section), not LLM text."""
        citations = []
        for score, doc in ranked_docs:
            meta = doc.metadata
            bits = []
            document_source = meta.get("document_source") or os.path.basename(meta.get("source", "unknown"))
            bits.append(document_source)
            if meta.get("chapter"):
                bits.append(f"Chapter {meta['chapter']}")
            if meta.get("section"):
                bits.append(f'"{meta["section"]}"')
            if meta.get("pages"):
                bits.append(f"Page {meta['pages']}")
            model = meta.get("model", "Unknown Model")
            category = meta.get("category", "General")
            citations.append(
                f"{', '.join(bits)} ({model} - {category}) [score {score:.3f}]"
            )
        return citations

    def _chunk_id(self, doc):
        source = os.path.basename(doc.metadata.get("source", "unknown"))
        index = doc.metadata.get("chunk_index", 0)
        return f"{source}#chunk-{index}"

    def _log_retrieval(self, record):
        os.makedirs(self.persist_dir, exist_ok=True)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=True) + "\n")
        print(
            f"Retrieval log: model={record.get('selected_model')} "
            f"decision={record.get('threshold_decision')} "
            f"best={record.get('best_score'):.3f} "
            f"chunks={len(record.get('retrieved', []))}"
        )

    def _refusal_result(self, best_score, safety_level, retrieval_log=None):
        return {
            "answer": "The provided documentation does not cover this topic. For this issue, please contact Dell Support at dell.com/support.",
            "sources": [],
            "num_sources": 0,
            "raw_source_docs": [],
            "confidence_score": best_score,
            "safety_level": safety_level,
            "retrieval_log": retrieval_log or {},
        }

    def prepare_answer(self, query, chat_history=None):
        """
        Retrieve chunks and build the prompt. Does not call the LLM.
        Returns a dict. If refused, 'answer' is already filled.
        """
        print(f"Processing query: {query}\n")
        safety_level = classify_safety(query)

        query_embedding = self._embed(query)
        ranked_all = self.vectorstore.similarity_search_with_scores(
            query_embedding, k=TOP_K, model_filter=self.model_filter, min_score=None
        )
        best_score = ranked_all[0][0] if ranked_all else 0.0
        ranked = [(score, doc) for score, doc in ranked_all if score >= RELEVANCE_THRESHOLD]

        log = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "query": query,
            "selected_model": self.model_filter,
            "best_score": round(best_score, 4),
            "threshold": RELEVANCE_THRESHOLD,
            "top_k": TOP_K,
            "safety_level": safety_level,
            "retrieved": [
                {
                    "chunk_id": self._chunk_id(doc),
                    "score": round(score, 4),
                    "model": doc.metadata.get("model"),
                    "pages": doc.metadata.get("pages"),
                    "section": doc.metadata.get("section"),
                    "kept": score >= RELEVANCE_THRESHOLD,
                }
                for score, doc in ranked_all
            ],
        }

        print(f"Best match relevance score: {best_score:.3f} (threshold: {RELEVANCE_THRESHOLD})")
        print(f"Safety classification: {safety_level}")

        if safety_level == "contact-support":
            log["threshold_decision"] = "refuse_safety"
            self._log_retrieval(log)
            print("Safety layer - directing user to Dell Support\n")
            result = self._refusal_result(best_score, safety_level, retrieval_log=log)
            result["answer"] = (
                "This looks like a hardware-repair, upgrade, or safety-sensitive issue. "
                "The manuals here are not a substitute for a technician. "
                "Please contact Dell Support at dell.com/support rather than attempting this yourself."
            )
            return {**result, "refused": True, "prompt": None}

        if not ranked:
            log["threshold_decision"] = "refuse_low_score"
            self._log_retrieval(log)
            print("Score below threshold - refusing to answer\n")
            return {**self._refusal_result(best_score, safety_level, retrieval_log=log), "refused": True, "prompt": None}

        log["threshold_decision"] = "answer"
        self._log_retrieval(log)

        source_docs = [doc for _, doc in ranked]
        context = "\n\n---\n\n".join(doc.page_content for doc in source_docs)
        history_block = _format_history(chat_history)
        prompt = SYSTEM_PROMPT.format(
            history_block=history_block,
            context=context,
            question=query,
        )
        citations = self._citations(ranked)
        return {
            "refused": False,
            "prompt": prompt,
            "answer": None,
            "sources": citations,
            "num_sources": len(source_docs),
            "raw_source_docs": source_docs,
            "confidence_score": best_score,
            "safety_level": safety_level,
            "retrieval_log": log,
        }

    def stream_tokens(self, prompt):
        """Yield LLM tokens as they are generated (for the Streamlit UI)."""
        stream = ollama.generate(
            model=self.LLM_MODEL,
            prompt=prompt,
            stream=True,
            keep_alive=OLLAMA_KEEP_ALIVE,
            options=OLLAMA_OPTIONS,
        )
        for chunk in stream:
            token = chunk.get("response", "")
            if token:
                yield token

    def answer_question(self, query, stream=False, chat_history=None):
        """Retrieve relevant chunks, build a grounded prompt, generate answer."""
        prepared = self.prepare_answer(query, chat_history=chat_history)
        if prepared["refused"]:
            return prepared

        if stream:
            return prepared, self.stream_tokens(prepared["prompt"])

        response = ollama.generate(
            model=self.LLM_MODEL,
            prompt=prepared["prompt"],
            stream=False,
            keep_alive=OLLAMA_KEEP_ALIVE,
            options=OLLAMA_OPTIONS,
        )
        prepared["answer"] = response["response"]
        return prepared

    def reload_from_disk(self):
        """Reload vector store from disk (much faster than re-embedding)."""
        if os.path.exists(self.vectors_file) and os.path.exists(self.docs_file):
            print(f"Loading vector database from {self.vectors_file}...")
            self.vectorstore.load(self.vectors_file, self.docs_file)
            self._load_index_meta()
            print(f"[OK] Loaded {len(self.vectorstore.docs)} chunks from disk\n")
            return True

        if os.path.exists(self.legacy_pickle):
            print(f"Migrating legacy pickle store at {self.legacy_pickle}...")
            self.vectorstore.load_legacy_pickle(self.legacy_pickle)
            os.makedirs(self.persist_dir, exist_ok=True)
            self.vectorstore.save(self.vectors_file, self.docs_file)
            self._write_index_meta(len(self.vectorstore.docs))
            print(f"[OK] Migrated {len(self.vectorstore.docs)} chunks to JSON + NumPy\n")
            return True

        print(f"No saved database found at {self.persist_dir}")
        return False

    def has_current_model_tags(self):
        """True if saved chunks use the current model-name strings."""
        models = {doc.metadata.get("model") for doc in self.vectorstore.docs}
        return bool(models.intersection({MODEL_XPS13, MODEL_INSPIRON15}))


def initialize_rag_system(chunks, use_saved_db=True, model_filter=None, force_rebuild=False):
    """Complete initialization pipeline for the RAG system."""
    rag = DellRAG()

    loaded = False
    if use_saved_db and not force_rebuild:
        loaded = rag.reload_from_disk()
        if loaded and not rag.has_current_model_tags():
            print("Saved index uses old model names - rebuilding so model filter works...")
            loaded = False
        elif loaded and not rag.fingerprint_matches():
            print("Corpus or embedding settings changed - rebuilding stale index...")
            loaded = False
    if not loaded:
        rag.build_vector_db(chunks)

    rag.build_qa_chain(model_filter=model_filter)

    return rag


if __name__ == "__main__":
    from load_docs import prepare_documents

    print("\n" + "=" * 60)
    print("TESTING RAG PIPELINE (Ollama embeddings + NumPy + Qwen)")
    print("=" * 60 + "\n")

    chunks = prepare_documents()

    # Build the vector DB ONCE (embeds all chunks from both models)
    rag = DellRAG()
    rag.build_vector_db(chunks)

    # ------------------------------------------------------------------
    # TEST 1: Model-filtered retrieval — same question, both models.
    # ------------------------------------------------------------------
    models_to_test = [MODEL_XPS13, MODEL_INSPIRON15]

    shared_query = "Battery not charging even when plugged in"

    print("\n" + "=" * 60)
    print(f"MODEL-FILTERED TEST - Same question, different models")
    print(f"Question: {shared_query}")
    print("=" * 60)

    for model in models_to_test:
        rag.build_qa_chain(model_filter=model)
        print(f"\n--- Model: {model} ---")
        result = rag.answer_question(shared_query)
        print(f"\nA: {result['answer']}")
        print(f"Confidence: {result['confidence_score']:.3f}")
        print(f"Safety: {result['safety_level']}")
        print(f"\nSources ({result['num_sources']}):")
        for source in result["sources"]:
            print(f"  - {source}")
        print("-" * 60)

    # ------------------------------------------------------------------
    # TEST 2: Out-of-scope query (should refuse due to safety / low score)
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("SAFETY TEST - Out-of-scope query (should refuse)")
    print("=" * 60)

    rag.build_qa_chain(model_filter=None)
    out_of_scope_query = "How do I upgrade my RAM?"
    print(f"\nQ: {out_of_scope_query}")
    result = rag.answer_question(out_of_scope_query)
    print(f"\nA: {result['answer']}")
    print(f"Confidence: {result['confidence_score']:.3f}")
    print(f"Safety: {result['safety_level']}")
    print("-" * 60)

    # ------------------------------------------------------------------
    # TEST 3: General queries (no model filter — searches everything)
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("GENERAL TEST - No model filter (searches all models)")
    print("=" * 60)

    rag.build_qa_chain(model_filter=None)

    test_queries = [
        "My WiFi isn't connecting to any networks",
        "Screen is too dim",
    ]

    for query in test_queries:
        print(f"\nQ: {query}")
        result = rag.answer_question(query)
        print(f"\nA: {result['answer']}")
        print(f"Confidence: {result['confidence_score']:.3f}")
        print(f"\nSources ({result['num_sources']}):")
        for source in result["sources"]:
            print(f"  - {source}")
        print("-" * 60)
