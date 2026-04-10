# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-04-10

### Added
- Core `Distiller` SDK: `ingest()`, `get_context()`, `status()`
- Knowledge base with 4 categories: api_docs, factor_registry, domain_rules, research_history
- Document chunker with paragraph merging
- SQLite FTS5 keyword index with BM25 ranking
- ChromaDB vector index with cosine similarity
- Hybrid retrieval with Reciprocal Rank Fusion (RRF)
- Token budget packer using tiktoken (cl100k_base)
- CLI commands: `distill query`, `distill add`, `distill status`
