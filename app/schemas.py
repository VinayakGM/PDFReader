from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class IngestResponse(BaseModel):
    file_name: str
    chunks_added: int
    message: str


class AskRequest(BaseModel):
    question: str
    top_k: int = 5
    source: Optional[str] = None


class SourceChunk(BaseModel):
    source: str
    page: Optional[int] = None
    chunk_index: int
    content_preview: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
