from __future__ import annotations

import sys

# Chroma requires sqlite >= 3.35. Some Linux Python builds ship older sqlite.
# This swaps stdlib sqlite3 with pysqlite3 when available.
try:
    import pysqlite3  # type: ignore

    sys.modules["sqlite3"] = pysqlite3
except Exception:
    pass

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.config import Settings as ChromaSettings

from app.constants import CHROMA_PERSIST_DIR


class VectorStore:
    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection: Collection = self.client.get_or_create_collection(
            name="pdf_chunks",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> None:
        if not ids:
            return
        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(
        self, query_embedding: list[float], top_k: int, source: str | None = None
    ) -> dict:
        query_args: dict = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if source:
            query_args["where"] = {"source": source}
        return self.collection.query(**query_args)
