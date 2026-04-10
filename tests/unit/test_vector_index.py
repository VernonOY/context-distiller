"""Tests for ChromaDB vector index."""

from __future__ import annotations

from pathlib import Path

import pytest

from context_distiller.core.models import Category, Chunk
from context_distiller.core.vector_index import VectorIndex


def _make_chunk(chunk_id: str, content: str, category: Category = Category.API_DOCS) -> Chunk:
    return Chunk(chunk_id=chunk_id, source="test.md", category=category, content=content, index=0)


@pytest.fixture
def vidx(tmp_path: Path) -> VectorIndex:
    return VectorIndex(persist_dir=tmp_path / "chroma")


class TestVectorIndex:
    def test_add_and_search(self, vidx: VectorIndex) -> None:
        chunks = [
            _make_chunk("a::0", "momentum factor based on past 20-day returns"),
            _make_chunk("b::0", "treasury bond yield curve analysis"),
        ]
        vidx.add_chunks(chunks)
        results = vidx.search("momentum returns performance", limit=5)
        assert len(results) >= 1
        assert results[0].chunk.chunk_id == "a::0"
        assert 0.0 <= results[0].score <= 1.0

    def test_search_empty_index(self, vidx: VectorIndex) -> None:
        results = vidx.search("anything", limit=5)
        assert results == []

    def test_count(self, vidx: VectorIndex) -> None:
        assert vidx.count() == 0
        vidx.add_chunks([_make_chunk("a::0", "test content")])
        assert vidx.count() == 1

    def test_clear(self, vidx: VectorIndex) -> None:
        vidx.add_chunks([_make_chunk("a::0", "test content")])
        assert vidx.count() == 1
        vidx.clear()
        assert vidx.count() == 0

    def test_no_duplicate_on_same_chunk_id(self, vidx: VectorIndex) -> None:
        chunk = _make_chunk("a::0", "original content")
        vidx.add_chunks([chunk])
        vidx.add_chunks([chunk])
        assert vidx.count() == 1

    def test_search_returns_scores_in_descending_order(self, vidx: VectorIndex) -> None:
        chunks = [
            _make_chunk("a::0", "stock price momentum factor alpha"),
            _make_chunk("b::0", "weather forecast rain prediction model"),
            _make_chunk("c::0", "equity momentum strategy returns"),
        ]
        vidx.add_chunks(chunks)
        results = vidx.search("momentum stock factor", limit=3)
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)
