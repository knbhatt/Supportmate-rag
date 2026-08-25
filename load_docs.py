"""
Document loading and chunking pipeline for Dell Laptop RAG system.
Supports multiple laptop models via subfolder structure:

    docs/
    ├── xps13/        -> tagged as "Dell XPS 13 9350"
    └── inspiron15/    -> tagged as "Dell Inspiron 15 3520"
"""

import hashlib
import re
from pathlib import Path
from typing import List

# Single source of truth for model names (used by UI + retrieval filter)
MODEL_XPS13 = "Dell XPS 13 9350"
MODEL_INSPIRON15 = "Dell Inspiron 15 3520"
LAPTOP_MODELS = [MODEL_XPS13, MODEL_INSPIRON15]

# Calibration (see README "Retrieval calibration"):
# 2000 chars ~ one troubleshooting section; 200-char overlap keeps steps intact
# across boundaries; together they fit top-3 chunks in a 2048-token context window.
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 200
# Bump this when chunk metadata shape changes so stale indexes rebuild.
INDEX_SCHEMA_VERSION = "page-metadata-v1"

_DOC_SOURCE_RE = re.compile(r"\*\*Document Source:\*\*\s*(.+)", re.IGNORECASE)
_SOURCE_LINE_RE = re.compile(r"\*\*Source:\*\*\s*(.+)")
_CHAPTER_RE = re.compile(r"Chapter\s+(\d+)", re.IGNORECASE)
_SECTION_RE = re.compile(r'"([^"]+)"')
_PAGE_RE = re.compile(r"Page\s+([\d]+(?:-[\d]+)?)", re.IGNORECASE)


class SimpleDocument:
    """Lightweight document container (avoids heavy langchain deps)."""
    def __init__(self, page_content: str, metadata: dict | None = None):
        self.page_content = page_content
        self.metadata = metadata or {}


def extract_document_source(text: str) -> str:
    """Pull the official manual title from the document header."""
    match = _DOC_SOURCE_RE.search(text or "")
    return match.group(1).strip() if match else ""


def extract_source_fields(text: str) -> dict:
    """
    Parse **Source:** lines into structured citation fields.
    Pages and sections are stored on the chunk so the UI does not depend
    on the LLM copying them out of the prose.
    """
    chapters = []
    sections = []
    pages = []
    for match in _SOURCE_LINE_RE.finditer(text or ""):
        line = match.group(1)
        chapters.extend(_CHAPTER_RE.findall(line))
        sections.extend(_SECTION_RE.findall(line))
        pages.extend(_PAGE_RE.findall(line))

    unique_pages = list(dict.fromkeys(pages))
    unique_sections = list(dict.fromkeys(sections))
    return {
        "chapter": chapters[0] if chapters else "",
        "section": unique_sections[0] if unique_sections else "",
        "pages": ", ".join(unique_pages),
        "all_sections": unique_sections,
    }


def compute_corpus_fingerprint(docs_dir: str = "./docs", embed_model: str = "nomic-embed-text") -> str:
    """Hash the active markdown corpus + embedding/chunk settings.

    If any source file or setting changes, the saved index is stale and must rebuild.
    """
    digest = hashlib.sha256()
    digest.update(embed_model.encode("utf-8"))
    digest.update(f"|{CHUNK_SIZE}|{CHUNK_OVERLAP}|{INDEX_SCHEMA_VERSION}".encode("utf-8"))
    skip_names = {"sources.md", "archive.md", "readme.md"}
    base = Path(docs_dir)
    if base.exists():
        for path in sorted(base.rglob("*.md")):
            if path.name.lower() in skip_names:
                continue
            digest.update(path.as_posix().encode("utf-8"))
            digest.update(path.read_bytes())
    return digest.hexdigest()


def load_documents(docs_dir: str = "./docs") -> list:
    """
    Recursively load all markdown documents from docs directory
    (including model subfolders like docs/xps13/, docs/inspiron15/).
    """
    print(f"Loading documents from {docs_dir}...")

    documents: List[SimpleDocument] = []
    base = Path(docs_dir)
    if not base.exists():
        print(f"Warning: docs directory {docs_dir} does not exist.")
        return documents

    skip_names = {"sources.md", "archive.md", "readme.md"}
    for p in base.rglob("*.md"):
        if p.name.lower() in skip_names:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            text = p.read_text(encoding="utf-8", errors="ignore")
        doc = SimpleDocument(
            page_content=text,
            metadata={
                "source": str(p),
                "document_source": extract_document_source(text),
            },
        )
        documents.append(doc)

    print(f"[OK] Loaded {len(documents)} documents")
    return documents


def chunk_documents(documents: list, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP) -> list:
    """
    Split documents into overlapping chunks.

    Chunking Strategy Rationale:
    - chunk_size=2000 characters (~300-350 words):
      * Large enough to capture an entire troubleshooting section or step
      * Prevents mid-sentence/mid-step cuts that would confuse the embedding model
      * Keeps semantic coherence so each chunk is usually a complete thought/procedure

    - chunk_overlap=200 characters:
      * Preserves context at chunk boundaries
      * Prevents important context from being lost between chunks
      * Ensures retrieval can match queries that span chunk boundaries

    Together, these settings ensure:
      1. Retrieved context is coherent and actionable (not fragmented)
      2. Top-3 chunks stay within LLM context window (2048 tokens ~ 8000 chars)
      3. Each chunk is independently retrievable by similarity search
    """
    print(f"Chunking documents (size={chunk_size}, overlap={chunk_overlap})...")

    chunks = []
    for doc in documents:
        text = getattr(doc, "page_content", str(doc))
        parent_meta = dict(getattr(doc, "metadata", {}) or {})
        src = parent_meta.get("source", "unknown")
        if not text:
            continue
        step = max(1, chunk_size - chunk_overlap)
        chunk_index = 0
        for i in range(0, max(1, len(text)), step):
            chunk_text = text[i : i + chunk_size]
            if not chunk_text.strip():
                continue
            meta = dict(parent_meta)
            meta["source"] = src
            meta["chunk_index"] = chunk_index
            chunk = SimpleDocument(page_content=chunk_text, metadata=meta)
            chunks.append(chunk)
            chunk_index += 1

    print(f"[OK] Created {len(chunks)} chunks")

    if chunks:
        print(f"\nSample chunk (first 200 chars):")
        print(f"Content: {chunks[0].page_content[:200]}...")
        print(f"Metadata: {chunks[0].metadata}\n")

    return chunks


def add_metadata(chunks: list) -> list:
    """
    Add metadata to chunks for filtering: brand, model, category, issue_type,
    plus structured page/section fields parsed from **Source:** lines.

    Model is determined from the subfolder name in the file path
    (e.g. docs/xps13/wifi_issues.md -> model = "Dell XPS 13 9350").
    Category is determined from the filename itself.

    This metadata enables model-specific retrieval - when a user selects
    "Dell Inspiron 15", only chunks tagged with that model are eligible
    for retrieval, preventing cross-model contamination.
    """
    print("Adding metadata to chunks...")

    for chunk in chunks:
        source_file = chunk.metadata.get("source", "unknown").lower()

        # --- Determine model from subfolder ---
        if "xps13" in source_file or "xps_13" in source_file:
            model = MODEL_XPS13
        elif "inspiron15" in source_file or "inspiron_15" in source_file:
            model = MODEL_INSPIRON15
        else:
            model = "Unknown Model"

        # --- Determine category from filename ---
        if "wifi" in source_file:
            category = "Connectivity - WiFi"
            issue_type = "WiFi"
        elif "battery" in source_file:
            category = "Power Management"
            issue_type = "Battery/Charging"
        elif "display" in source_file:
            category = "Display/Screen"
            issue_type = "Display"
        elif "audio" in source_file:
            category = "Audio/Sound"
            issue_type = "Audio"
        else:
            category = "General"
            issue_type = "Other"

        source_fields = extract_source_fields(chunk.page_content)

        chunk.metadata.update({
            "brand": "Dell",
            "model": model,
            "category": category,
            "issue_type": issue_type,
            "document_type": "User Manual / Troubleshooting Guide",
            "chapter": source_fields["chapter"],
            "section": source_fields["section"],
            "pages": source_fields["pages"],
            "all_sections": source_fields["all_sections"],
        })

    print(f"[OK] Added metadata to {len(chunks)} chunks")
    return chunks


def prepare_documents(docs_dir: str = "./docs") -> list:
    """End-to-end pipeline: load -> chunk -> add metadata."""
    print("=" * 60)
    print("DOCUMENT PREPARATION PIPELINE")
    print("=" * 60)

    documents = load_documents(docs_dir)
    chunks = chunk_documents(documents)
    chunks = add_metadata(chunks)

    print("\n" + "=" * 60)
    print(f"PIPELINE COMPLETE: {len(chunks)} chunks ready for embedding")
    print("=" * 60 + "\n")

    return chunks


if __name__ == "__main__":
    chunks = prepare_documents()

    print("\nDOCUMENT STATISTICS:")
    print(f"Total chunks: {len(chunks)}")

    # Count by model
    models = {}
    for chunk in chunks:
        m = chunk.metadata.get("model", "Unknown")
        models[m] = models.get(m, 0) + 1

    print("\nChunks by model:")
    for m, count in sorted(models.items()):
        print(f"  {m}: {count}")

    # Count by category
    categories = {}
    for chunk in chunks:
        cat = chunk.metadata.get("category", "Unknown")
        categories[cat] = categories.get(cat, 0) + 1

    print("\nChunks by category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")

    with_pages = sum(1 for c in chunks if c.metadata.get("pages"))
    print(f"\nChunks with parsed page citations: {with_pages}/{len(chunks)}")
    print(f"Corpus fingerprint: {compute_corpus_fingerprint()}")
