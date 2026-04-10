"""Tests for core data models."""

from __future__ import annotations

from context_distiller.core.models import Category, Chunk, Document, SearchResult


class TestDocument:
    def test_create_document(self) -> None:
        doc = Document(
            source="api_docs/adapter.md",
            category=Category.API_DOCS,
            content="# DataAdapter API\n\nGet price data.",
        )
        assert doc.source == "api_docs/adapter.md"
        assert doc.category == Category.API_DOCS
        assert doc.content == "# DataAdapter API\n\nGet price data."

    def test_document_title_from_first_heading(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.DOMAIN_RULES,
            content="# My Title\n\nBody text.",
        )
        assert doc.title == "My Title"

    def test_document_title_fallback_to_source(self) -> None:
        doc = Document(
            source="notes.txt",
            category=Category.DOMAIN_RULES,
            content="No heading here, just text.",
        )
        assert doc.title == "notes.txt"


class TestChunk:
    def test_create_chunk(self) -> None:
        chunk = Chunk(
            chunk_id="api_docs/adapter.md::0",
            source="api_docs/adapter.md",
            category=Category.API_DOCS,
            content="Get price data for symbols.",
            index=0,
        )
        assert chunk.chunk_id == "api_docs/adapter.md::0"
        assert chunk.category == Category.API_DOCS
        assert chunk.index == 0


class TestSearchResult:
    def test_create_search_result(self) -> None:
        chunk = Chunk(
            chunk_id="test::0",
            source="test.md",
            category=Category.FACTOR_REGISTRY,
            content="factor definition",
            index=0,
        )
        result = SearchResult(chunk=chunk, score=0.85)
        assert result.score == 0.85
        assert result.chunk.content == "factor definition"

    def test_search_results_sortable_by_score(self) -> None:
        c1 = Chunk(chunk_id="a::0", source="a", category=Category.API_DOCS, content="a", index=0)
        c2 = Chunk(chunk_id="b::0", source="b", category=Category.API_DOCS, content="b", index=0)
        r1 = SearchResult(chunk=c1, score=0.5)
        r2 = SearchResult(chunk=c2, score=0.9)
        ranked = sorted([r1, r2], key=lambda r: r.score, reverse=True)
        assert ranked[0].score == 0.9
