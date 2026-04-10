"""Tests for hybrid retriever with Reciprocal Rank Fusion."""

from __future__ import annotations

from pathlib import Path

import pytest

from context_distiller.core.fts_index import FtsIndex
from context_distiller.core.models import Category, Chunk
from context_distiller.core.retriever import HybridRetriever
from context_distiller.core.vector_index import VectorIndex


def _make_chunk(chunk_id: str, content: str) -> Chunk:
    return Chunk(
        chunk_id=chunk_id, source="test.md", category=Category.API_DOCS, content=content, index=0
    )


@pytest.fixture
def retriever(tmp_path: Path) -> HybridRetriever:
    fts = FtsIndex(db_path=tmp_path / "fts.db")
    vec = VectorIndex(persist_dir=tmp_path / "chroma")
    return HybridRetriever(fts_index=fts, vector_index=vec)


class TestHybridRetriever:
    def test_search_combines_both_indices(self, retriever: HybridRetriever) -> None:
        chunks = [
            _make_chunk("a::0", "momentum factor calculates past returns over lookback period"),
            _make_chunk("b::0", "bond yield curve inversion predicts recession"),
            _make_chunk("c::0", "volume price divergence alpha signal"),
        ]
        retriever.fts_index.add_chunks(chunks)
        retriever.vector_index.add_chunks(chunks)

        results = retriever.search("momentum returns factor", limit=3)
        assert len(results) >= 1
        assert results[0].chunk.chunk_id == "a::0"

    def test_search_empty_indices(self, retriever: HybridRetriever) -> None:
        results = retriever.search("anything", limit=5)
        assert results == []

    def test_results_have_positive_scores(self, retriever: HybridRetriever) -> None:
        chunks = [_make_chunk("a::0", "test content about factors")]
        retriever.fts_index.add_chunks(chunks)
        retriever.vector_index.add_chunks(chunks)
        results = retriever.search("factors", limit=5)
        for r in results:
            assert r.score > 0.0

    def test_limit_respected(self, retriever: HybridRetriever) -> None:
        chunks = [_make_chunk(f"c::{i}", f"chunk number {i} about trading") for i in range(10)]
        retriever.fts_index.add_chunks(chunks)
        retriever.vector_index.add_chunks(chunks)
        results = retriever.search("trading", limit=3)
        assert len(results) <= 3

    def test_deduplication_across_indices(self, retriever: HybridRetriever) -> None:
        chunks = [_make_chunk("a::0", "momentum factor returns")]
        retriever.fts_index.add_chunks(chunks)
        retriever.vector_index.add_chunks(chunks)
        results = retriever.search("momentum", limit=10)
        chunk_ids = [r.chunk.chunk_id for r in results]
        assert len(chunk_ids) == len(set(chunk_ids)), "duplicate chunk_ids in results"
