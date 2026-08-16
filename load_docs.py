"""
Document loading and chunking pipeline for Dell Laptop RAG system.
Supports multiple laptop models via subfolder structure:

    docs/
    ├── xps13/        -> tagged as "Dell XPS 13 (2023)"
    └── inspiron15/    -> tagged as "Dell Inspiron 15 (2023)"
"""

from pathlib import Path
from typing import List


class SimpleDocument:
    """Lightweight document container"""
    def __init__(self, page_content: str, metadata: dict | None = None):
        self.page_content = page_content
        self.metadata = metadata or {}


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

    for p in base.rglob("*.md"):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            text = p.read_text(encoding="utf-8", errors="ignore")
        doc = SimpleDocument(page_content=text, metadata={"source": str(p)})
        documents.append(doc)

    print(f"[OK] Loaded {len(documents)} documents")
    return documents


def chunk_documents(documents: list, chunk_size: int = 2000, chunk_overlap: int = 200) -> list:
    """Split documents into overlapping chunks."""
    print(f"Chunking documents (size={chunk_size}, overlap={chunk_overlap})...")

    chunks = []
    for doc in documents:
        text = getattr(doc, "page_content", str(doc))
        src = getattr(doc, "metadata", {}).get("source", "unknown")
        if not text:
            continue
        step = max(1, chunk_size - chunk_overlap)
        for i in range(0, max(1, len(text)), step):
            chunk_text = text[i : i + chunk_size]
            if not chunk_text.strip():
                continue
            chunk = SimpleDocument(page_content=chunk_text, metadata={"source": src})
            chunks.append(chunk)

    print(f"[OK] Created {len(chunks)} chunks")

    if chunks:
        print(f"\nSample chunk (first 200 chars):")
        print(f"Content: {chunks[0].page_content[:200]}...")
        print(f"Metadata: {chunks[0].metadata}\n")

    return chunks


def add_metadata(chunks: list) -> list:
    """
    Add metadata to chunks for filtering: brand, model, category, issue_type.

    Model is determined from the subfolder name in the file path
    (e.g. docs/xps13/wifi_issues.md -> model = "Dell XPS 13 (2023)").
    Category is determined from the filename itself.
    """
    print("Adding metadata to chunks...")

    for chunk in chunks:
        source_file = chunk.metadata.get("source", "unknown").lower()

        # --- Determine model from subfolder ---
        if "xps13" in source_file or "xps_13" in source_file:
            model = "Dell XPS 13 (2023)"
        elif "inspiron15" in source_file or "inspiron_15" in source_file:
            model = "Dell Inspiron 15 (2023)"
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

        chunk.metadata.update({
            "brand": "Dell",
            "model": model,
            "category": category,
            "issue_type": issue_type,
            "document_type": "User Manual / Troubleshooting Guide",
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
