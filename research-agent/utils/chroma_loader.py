"""
utils/chroma_loader.py

Loads faculty profile .txt files, chunks them, generates local embeddings
using Sentence-Transformers, and stores/retrieves them from a persistent
ChromaDB collection.

No external faculty database, no scraping, no Pinecone/Weaviate/Supabase.
Everything here is local.
"""

import os
import glob
from typing import List, Dict, Any

import chromadb
from chromadb.utils import embedding_functions
from langchain.text_splitter import RecursiveCharacterTextSplitter

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/vectorstore")
FACULTY_DATA_DIR = os.getenv("FACULTY_DATA_DIR", "./data/faculty")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
COLLECTION_NAME = "faculty_profiles"


def _get_embedding_function():
    """Local Sentence-Transformers embedding function (no API calls)."""
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )


def _get_client() -> chromadb.PersistentClient:
    os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)


def _parse_faculty_name(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.lower().startswith("name:"):
            return line.split(":", 1)[1].strip()
    return fallback


def build_or_load_collection(force_rebuild: bool = False):
    """
    Builds the Chroma collection from faculty text files if it doesn't
    already exist (or if force_rebuild=True), otherwise loads it as-is.
    """
    client = _get_client()
    embed_fn = _get_embedding_function()

    existing = [c.name for c in client.list_collections()]
    if COLLECTION_NAME in existing and not force_rebuild:
        return client.get_collection(name=COLLECTION_NAME, embedding_function=embed_fn)

    if COLLECTION_NAME in existing and force_rebuild:
        client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME, embedding_function=embed_fn
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=50, separators=["\n\n", "\n", ". "]
    )

    file_paths = sorted(glob.glob(os.path.join(FACULTY_DATA_DIR, "*.txt")))
    if not file_paths:
        raise FileNotFoundError(
            f"No faculty profile .txt files found in {FACULTY_DATA_DIR}"
        )

    ids, docs, metadatas = [], [], []
    for path in file_paths:
        with open(path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        faculty_name = _parse_faculty_name(raw_text, fallback=os.path.basename(path))
        chunks = splitter.split_text(raw_text)

        for i, chunk in enumerate(chunks):
            ids.append(f"{os.path.basename(path)}::chunk{i}")
            docs.append(chunk)
            metadatas.append(
                {
                    "faculty_name": faculty_name,
                    "source_file": os.path.basename(path),
                    "chunk_index": i,
                }
            )

    collection.add(ids=ids, documents=docs, metadatas=metadatas)
    return collection


def query_faculty(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Semantic similarity search over faculty profiles.
    Returns a list of {faculty_name, source_file, text, score} dicts,
    deduplicated by faculty_name (keeping the best-scoring chunk per faculty).
    """
    collection = build_or_load_collection()
    results = collection.query(query_texts=[query], n_results=top_k * 3)

    seen = {}
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    for doc, meta, dist in zip(docs, metas, dists):
        name = meta["faculty_name"]
        similarity = 1 - dist  # cosine distance -> similarity
        if name not in seen or similarity > seen[name]["score"]:
            seen[name] = {
                "faculty_name": name,
                "source_file": meta["source_file"],
                "text": doc,
                "score": round(float(similarity), 4),
            }

    ranked = sorted(seen.values(), key=lambda x: x["score"], reverse=True)
    return ranked[:top_k]


def get_full_profile(faculty_name: str) -> str:
    """Fetches and reassembles the full raw profile text for one faculty member."""
    for path in glob.glob(os.path.join(FACULTY_DATA_DIR, "*.txt")):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        if faculty_name.lower() in text.lower():
            return text
    return ""


def list_all_faculty() -> List[Dict[str, str]]:
    """Returns [{name, research_areas, source_file}, ...] for all faculty."""
    out = []
    for path in sorted(glob.glob(os.path.join(FACULTY_DATA_DIR, "*.txt"))):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        name = _parse_faculty_name(text, fallback=os.path.basename(path))
        areas = ""
        for line in text.splitlines():
            if line.lower().startswith("research areas:"):
                areas = line.split(":", 1)[1].strip()
                break
        out.append({"name": name, "research_areas": areas, "source_file": os.path.basename(path)})
    return out
