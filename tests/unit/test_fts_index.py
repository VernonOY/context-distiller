"""Tests for SQLite FTS5 keyword index."""

from __future__ import annotations

from pathlib import Path

import pytest

from context_distiller.core.fts_index import FtsIndex
from context_distiller.core.models import Category, Chunk


def _make_chunk(chunk_id: str, content: str, category: Category = Category.API_DOCS) -> Chunk:
    return Chunk(chunk_id=chunk_id, source="test.md", category=category, content=content, index=0)


@pytest.fixture
def fts(tmp_path: Path) -> FtsIndex:
    return FtsIndex(db_path=tmp_path / "test.db")


class TestFtsIndex:
    def test_add_and_search(self, fts: FtsIndex) -> None:
        chunks = [
            _make_chunk("a::0", "momentum factor uses past returns"),
            _make_chunk("b::0", "volume weighted average price calculation"),
        ]
        fts.add_chunks(chunks)
        results = fts.search("momentum returns", limit=5)
        assert len(results) >= 1
        assert results[0].chunk.chunk_id == "a::0"

    def test_search_empty_index(self, fts: FtsIndex) -> None:
        results = fts.search("anything", limit=5)
        assert results == []

    def test_count(self, fts: FtsIndex) -> None:
        assert fts.count() == 0
        fts.add_chunks([_make_chunk("a::0", "test content")])
        assert fts.count() == 1

    def test_clear(self, fts: FtsIndex) -> None:
        fts.add_chunks([_make_chunk("a::0", "test content")])
        assert fts.count() == 1
        fts.clear()
        assert fts.count() == 0

    def test_no_duplicate_on_same_chunk_id(self, fts: FtsIndex) -> None:
        chunk = _make_chunk("a::0", "original content")
        fts.add_chunks([chunk])
        fts.add_chunks([chunk])
        assert fts.count() == 1

    def test_search_chinese(self, fts: FtsIndex) -> None:
        chunks = [
            _make_chunk("a::0", "动量因子使用过去收益率计算"),
            _make_chunk("b::0", "成交量加权平均价格"),
        ]
        fts.add_chunks(chunks)
        results = fts.search("动量 收益率", limit=5)
        assert len(results) >= 1

    def test_in_memory_mode(self) -> None:
        fts = FtsIndex(db_path=None)
        fts.add_chunks([_make_chunk("a::0", "in-memory test")])
        assert fts.count() == 1
        results = fts.search("memory test", limit=5)
        assert len(results) == 1
