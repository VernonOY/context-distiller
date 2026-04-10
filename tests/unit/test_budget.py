"""Tests for token budget packer."""

from __future__ import annotations

from context_distiller.core.budget import BudgetPacker
from context_distiller.core.models import Category, Chunk, SearchResult


def _make_result(chunk_id: str, content: str, score: float = 0.5) -> SearchResult:
    chunk = Chunk(
        chunk_id=chunk_id,
        source="test.md",
        category=Category.API_DOCS,
        content=content,
        index=0,
    )
    return SearchResult(chunk=chunk, score=score)


class TestBudgetPacker:
    def test_packs_within_budget(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        results = [
            _make_result("a::0", "Short text about momentum factor.", score=0.9),
            _make_result("b::0", "Another piece about value investing.", score=0.7),
        ]
        packed = packer.pack(results, token_budget=100)
        assert len(packed) >= 1
        total_tokens = sum(packer.count_tokens(r.chunk.content) for r in packed)
        assert total_tokens <= 100

    def test_respects_ranking_order(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        results = [
            _make_result("a::0", "First and best result.", score=0.9),
            _make_result("b::0", "Second result.", score=0.7),
            _make_result("c::0", "Third result.", score=0.5),
        ]
        packed = packer.pack(results, token_budget=1000)
        ids = [r.chunk.chunk_id for r in packed]
        assert ids == ["a::0", "b::0", "c::0"]

    def test_skips_chunks_that_exceed_remaining_budget(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        results = [
            _make_result("a::0", "Short.", score=0.9),
            _make_result("b::0", "x " * 500, score=0.7),
            _make_result("c::0", "Also short.", score=0.5),
        ]
        packed = packer.pack(results, token_budget=20)
        packed_ids = [r.chunk.chunk_id for r in packed]
        assert "a::0" in packed_ids
        assert "b::0" not in packed_ids

    def test_empty_results(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        packed = packer.pack([], token_budget=100)
        assert packed == []

    def test_zero_budget(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        results = [_make_result("a::0", "Some text.")]
        packed = packer.pack(results, token_budget=0)
        assert packed == []

    def test_count_tokens(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        count = packer.count_tokens("Hello, world!")
        assert isinstance(count, int)
        assert count > 0

    def test_format_context(self) -> None:
        packer = BudgetPacker(model="cl100k_base")
        results = [
            _make_result("a::0", "Momentum factor definition.", score=0.9),
            _make_result("b::0", "Volume analysis method.", score=0.7),
        ]
        packed = packer.pack(results, token_budget=1000)
        text = packer.format_context(packed)
        assert "Momentum factor definition." in text
        assert "Volume analysis method." in text
        assert "---" in text
