"""Tests for document chunker."""

from __future__ import annotations

from context_distiller.core.chunker import chunk_document
from context_distiller.core.models import Category, Document


class TestChunkDocument:
    def test_single_paragraph_stays_one_chunk(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.API_DOCS,
            content="A short paragraph of text.",
        )
        chunks = chunk_document(doc, max_chunk_chars=500)
        assert len(chunks) == 1
        assert chunks[0].content == "A short paragraph of text."
        assert chunks[0].chunk_id == "test.md::0"
        assert chunks[0].source == "test.md"
        assert chunks[0].category == Category.API_DOCS
        assert chunks[0].index == 0

    def test_splits_on_double_newline(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.API_DOCS,
            content="Paragraph one.\n\nParagraph two.\n\nParagraph three.",
        )
        # Each paragraph is 14 chars; "Paragraph one.\n\nParagraph two." is 31 chars.
        # With max_chunk_chars=20, no two paragraphs can merge, so we get 3 chunks.
        chunks = chunk_document(doc, max_chunk_chars=20)
        assert len(chunks) == 3
        assert chunks[0].content == "Paragraph one."
        assert chunks[1].content == "Paragraph two."
        assert chunks[2].content == "Paragraph three."
        assert chunks[2].index == 2

    def test_merges_small_paragraphs_under_limit(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.API_DOCS,
            content="A.\n\nB.\n\nC.",
        )
        chunks = chunk_document(doc, max_chunk_chars=100)
        assert len(chunks) == 1
        assert "A." in chunks[0].content
        assert "C." in chunks[0].content

    def test_respects_max_chunk_chars(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.API_DOCS,
            content="A" * 20 + "\n\n" + "B" * 20 + "\n\n" + "C" * 20,
        )
        chunks = chunk_document(doc, max_chunk_chars=30)
        assert len(chunks) == 3

    def test_empty_content_returns_empty(self) -> None:
        doc = Document(source="empty.md", category=Category.API_DOCS, content="")
        chunks = chunk_document(doc)
        assert chunks == []

    def test_whitespace_only_paragraphs_filtered(self) -> None:
        doc = Document(
            source="test.md",
            category=Category.API_DOCS,
            content="Real content.\n\n   \n\nMore content.",
        )
        chunks = chunk_document(doc, max_chunk_chars=500)
        for chunk in chunks:
            assert chunk.content.strip() != ""

    def test_default_max_chunk_chars(self) -> None:
        doc = Document(source="test.md", category=Category.API_DOCS, content="Hello world.")
        chunks = chunk_document(doc)
        assert len(chunks) == 1
