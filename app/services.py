from __future__ import annotations

import os
import uuid

from app import logger
from app.constants import (
    CHROMA_PERSIST_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    MAX_CONTEXT_CHUNKS,
    UPLOAD_DIR,
)
from app.llm import embed_query, embed_text, generate_answer
from app.pdf_utils import chunk_text, extract_pdf_pages
from app.schemas import AskResponse, SourceChunk
from app.vector_store import VectorStore
from app.logger import setup_logger
from app.middleware import logging_middleware


vector_store = VectorStore()


def ingest_pdf(file_path: str, source_name: str) -> int:
    pages = extract_pdf_pages(file_path)
    ids: list[str] = []
    docs: list[str] = []
    embeddings: list[list[float]] = []
    metadatas: list[dict] = []

    for page_data in pages:
        page_no = page_data["page"]
        chunks = chunk_text(
            page_data["text"],
            chunk_size=CHUNK_SIZE,
            overlap=CHUNK_OVERLAP,
        )
        for idx, chunk in enumerate(chunks):
            ids.append(str(uuid.uuid4()))
            docs.append(chunk)
            embeddings.append(embed_text(chunk))
            metadatas.append(
                {
                    "source": source_name,
                    "page": page_no,
                    "chunk_index": idx,
                }
            )

    vector_store.add_chunks(ids, docs, embeddings, metadatas)
    logger.info(f"embedding are inserted successfully : {len(ids)}")
    return len(ids)


def answer_question(question: str, top_k: int, source: str | None = None):
    query_embedding = embed_query(question)
    results = vector_store.query(
        query_embedding=query_embedding,
        top_k=top_k,
        source=source,
    )


    documents = (results.get("documents") or [[]])[0]
    metadatas = (results.get("metadatas") or [[]])[0]

    context_docs = documents[:MAX_CONTEXT_CHUNKS]
    answer = generate_answer(question=question, context_blocks=context_docs)

    sources: list[SourceChunk] = []
    for doc, metadata in zip(documents, metadatas):
        sources.append(
            SourceChunk(
                source=metadata.get("source", "unknown"),
                page=metadata.get("page"),
                chunk_index=metadata.get("chunk_index", -1),
                content_preview=doc[:200].replace("\n", " "),
            )
        )

    return answer


def ensure_data_dirs() -> None:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
