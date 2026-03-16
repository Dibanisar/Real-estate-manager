"""Data models for lease information retrieval."""

from typing import List

from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """A chunk of lease document with search scores."""
    content: str
    section: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    bm25_score: float = Field(default=0.0)
    rrf_score: float = Field(default=0.0)


class LeaseResponse(BaseModel):
    """Response containing lease information."""
    answer: str
    source_chunks: List[DocumentChunk]
    confidence: float = Field(ge=0.0, le=1.0)
