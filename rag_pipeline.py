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
import pickle
import numpy as np
import ollama
from concurrent.futures import ThreadPoolExecutor, as_completed

# Ensure UTF-8 output on Windows consoles to prevent UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


SYSTEM_PROMPT = """You are a Dell laptop troubleshooting assistant.

CRITICAL RULES:
1. ONLY use facts and instructions explicitly present in the provided documentation context.
2. Provide all relevant step-by-step troubleshooting instructions found in the documentation cleanly and completely.
3. Cite the source document at the end of your answer.
4. If the context does not directly contain the answer, say that the documentation does not cover the question. Do not answer from general knowledge, even if you know the answer.
5. For hardware repairs or OS installations, direct the user to Dell Support.

Documentation:
{context}

Question: {question}

Troubleshooting Steps:"""

# Ollama generation options tuned for speed and complete answers
OLLAMA_OPTIONS = {
    "num_predict": 1024,   # generous token cap so answers finish naturally without cutoffs
    "num_ctx": 2048,       # context window
    "temperature": 0.2,    # focused, deterministic output
    "top_k": 20,
    "top_p": 0.8,
    "repeat_penalty": 1.1,
}


class SimpleVectorStore:
    """
    Optimized in-memory vector store using pre-normalized 2D NumPy array matrix
    for fast single-pass cosine similarity calculation.
    Replaces ChromaDB — no compiled/Rust dependencies required.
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

    def similarity_search(self, query_embedding, k=3, model_filter=None):
        return [
            doc for _, doc in self.similarity_search_with_scores(
                query_embedding, k=k, model_filter=model_filter
            )
        ]

    def similarity_search_with_scores(self, query_embedding, k=3, model_filter=None):
        if self.vectors is None or len(self.docs) == 0:
            return []

        q = np.array(query_embedding, dtype=np.float32)
        q_norm = q / (np.linalg.norm(q) + 1e-8)

        # Single-pass matrix multiplication for cosine similarity across all documents
        scores = np.dot(self.vectors, q_norm)

        if model_filter:
            valid_indices = [
                i for i, doc in enumerate(self.docs)
                if doc.metadata.get("model") == model_filter
            ]
            if not valid_indices:
                return []
            scored = [(scores[i], self.docs[i]) for i in valid_indices]
            scored.sort(key=lambda x: x[0], reverse=True)
            return scored[:k]
        else:
            top_k_indices = np.argsort(scores)[::-1][:k]
            return [(scores[i], self.docs[i]) for i in top_k_indices]

    def save(self, path):
        with open(path, "wb") as f:
            pickle.dump({"vectors": self.vectors, "docs": self.docs}, f)

    def load(self, path):
        with open(path, "rb") as f:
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
    MIN_RELEVANCE_SCORE = 0.50
    OUT_OF_SCOPE_ANSWER = (
        "I can't answer that from the Dell troubleshooting documentation. "
        "Please ask about WiFi, battery/charging, display, or audio issues "
        "for the supported Dell laptop models."
    )

    def __init__(self, persist_dir="./chroma_db"):
        print("Initializing RAG System...")
        self.persist_dir = persist_dir
        self.persist_file = os.path.join(persist_dir, "vector_store.pkl")

        self.vectorstore = SimpleVectorStore()
        self.model_filter = None

        print(f"  Embedding model: {self.EMBED_MODEL} (via Ollama)")
        print(f"  LLM: {self.LLM_MODEL} (via Ollama)")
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
        self.vectorstore.save(self.persist_file)

        print(f"[OK] Vector database created with {len(chunks)} chunks")
        print(f"  Saved to: {self.persist_file}\n")

    def build_qa_chain(self, model_filter=None):
        """Configure retrieval filtering (e.g. restrict to one laptop model)."""
        self.model_filter = model_filter
        print("[OK] QA chain ready\n")

    def answer_question(self, query, stream=False):
        """Retrieve relevant chunks, build a grounded prompt, generate answer (supports streaming)."""
        print(f"Processing query: {query}\n")

        # 1. Embed the query
        query_embedding = self._embed(query)

        # 2. Retrieve top-k relevant chunks (optionally filtered by model)
        scored_docs = self.vectorstore.similarity_search_with_scores(
            query_embedding, k=3, model_filter=self.model_filter
        )

        # Similarity search always has a nearest neighbor, even for unrelated questions.
        # Refuse before generation when the best chunk is below the calibrated relevance floor.
        if not scored_docs or float(scored_docs[0][0]) < self.MIN_RELEVANCE_SCORE:
            if stream:
                return {
                    "answer_stream": iter([self.OUT_OF_SCOPE_ANSWER]),
                    "sources": [],
                    "num_sources": 0,
                    "raw_source_docs": [],
                }
            return {
                "answer": self.OUT_OF_SCOPE_ANSWER,
                "sources": [],
                "num_sources": 0,
                "raw_source_docs": [],
            }

        source_docs = [doc for _, doc in scored_docs]

        # 3. Build grounded context
        context = "\n\n---\n\n".join(doc.page_content for doc in source_docs)

        # 4. Build the prompt
        full_prompt = SYSTEM_PROMPT.format(context=context, question=query)

        # 5. Build citations
        citations = []
        for doc in source_docs:
            source = doc.metadata.get("source", "unknown")
            category = doc.metadata.get("category", "General")
            model = doc.metadata.get("model", "Unknown Model")
            citations.append(f"{source} ({model} - {category})")

        if stream:
            # Return token generator for real-time streaming UI
            response_stream = ollama.generate(model=self.LLM_MODEL, prompt=full_prompt, stream=True, options=OLLAMA_OPTIONS)
            def token_generator():
                for chunk in response_stream:
                    yield chunk.get("response", "")

            return {
                "answer_stream": token_generator(),
                "sources": citations,
                "num_sources": len(source_docs),
                "raw_source_docs": source_docs,
            }
        else:
            response = ollama.generate(model=self.LLM_MODEL, prompt=full_prompt, stream=False, options=OLLAMA_OPTIONS)
            answer = response["response"]
            return {
                "answer": answer,
                "sources": citations,
                "num_sources": len(source_docs),
                "raw_source_docs": source_docs,
            }

    def reload_from_disk(self):
        """Reload vector store from disk (much faster than re-embedding)."""
        if os.path.exists(self.persist_file):
            print(f"Loading vector database from {self.persist_file}...")
            self.vectorstore.load(self.persist_file)
            print(f"[OK] Loaded {len(self.vectorstore.docs)} chunks from disk\n")
            return True
        else:
            print(f"No saved database found at {self.persist_file}")
            return False


def initialize_rag_system(chunks, use_saved_db=True, model_filter=None):
    """Complete initialization pipeline for the RAG system."""
    rag = DellRAG()

    if use_saved_db and rag.reload_from_disk():
        pass
    else:
        rag.build_vector_db(chunks)

    rag.build_qa_chain(model_filter=model_filter)

    return rag


if __name__ == "__main__":
    from load_docs import prepare_documents

    print("\n" + "=" * 60)
    print("TESTING RAG PIPELINE (Ollama embeddings + NumPy + Mistral)")
    print("=" * 60 + "\n")

    chunks = prepare_documents()

    # Build the vector DB ONCE (embeds all chunks from both models)
    rag = DellRAG()
    rag.build_vector_db(chunks)

    # ------------------------------------------------------------------
    # TEST 1: Model-filtered retrieval — same question, both models.
    # This proves metadata filtering works: answers should differ based
    # on each laptop's actual specs (e.g. USB-C vs. barrel charger).
    # ------------------------------------------------------------------
    models_to_test = [
        "Dell XPS 13 (2023)",
        "Dell Inspiron 15 (2023)",
    ]

    shared_query = "Battery not charging even when plugged in"

    print("\n" + "=" * 60)
    print(f"MODEL-FILTERED TEST — Same question, different models")
    print(f"Question: {shared_query}")
    print("=" * 60)

    for model in models_to_test:
        rag.build_qa_chain(model_filter=model)
        print(f"\n--- Model: {model} ---")
        result = rag.answer_question(shared_query)
        print(f"\nA: {result['answer']}")
        print(f"\nSources ({result['num_sources']}):")
        for source in result["sources"]:
            print(f"  - {source}")
        print("-" * 60)

    # ------------------------------------------------------------------
    # TEST 2: General queries (no model filter — searches everything)
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("GENERAL TEST — No model filter (searches all models)")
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
        print(f"\nSources ({result['num_sources']}):")
        for source in result["sources"]:
            print(f"  - {source}")
        print("-" * 60)
