# context-distiller

**Smart quantitative domain knowledge manager for LLM context injection.**

> Let your LLM truly understand quant — dynamically inject the most relevant domain knowledge based on the task at hand.

[![CI](https://github.com/VernonOY/context-distiller/actions/workflows/ci.yml/badge.svg)](https://github.com/VernonOY/context-distiller/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## The Problem

When using LLMs for quantitative research, they lack crucial domain context: your data API specifics, existing factor definitions, A-share trading rules, and past experiment results. Copy-pasting context manually is tedious and wastes tokens on irrelevant information.

## The Solution

context-distiller maintains a structured knowledge base and uses **hybrid retrieval** (vector similarity + keyword matching) to select only the most relevant context for each task, packed within your token budget.

## Quick Start

### Install

```bash
pip install context-distiller
# or
uv add context-distiller
```

### 1. Organize your knowledge base

```
knowledge_base/
├── api_docs/           # Your data API documentation
├── factor_registry/    # Existing factor definitions + metrics
├── domain_rules/       # A-share trading rules, limits, etc.
└── research_history/   # Past experiment summaries
```

### 2. Ingest & Query (CLI)

```bash
# Index all documents
distill add --kb ./knowledge_base

# Query for relevant context
distill query "帮我实现一个量价背离因子" --budget 4000

# Check status
distill status --kb ./knowledge_base
```

### 3. Use as SDK

```python
from context_distiller import Distiller

distiller = Distiller(knowledge_dir="./knowledge_base")
distiller.ingest()

context = distiller.get_context(
    task="帮我实现一个量价背离因子，用过去20日数据",
    token_budget=4000,
)
# Returns: relevant factor definitions + data API usage + trading rules
```

## How It Works

```
Document → Chunker → ┌─ FTS5 (keyword) ─┐
                      │                   │→ RRF Fusion → Budget Packer → Context
                      └─ ChromaDB (vector)┘
```

1. **Chunking**: Documents split into paragraphs, small ones merged up to 1000 chars
2. **Dual indexing**: Each chunk indexed in SQLite FTS5 (BM25) and ChromaDB (cosine similarity)
3. **Hybrid retrieval**: Both indices queried, results merged via Reciprocal Rank Fusion (RRF)
4. **Budget packing**: Top chunks greedily packed within token budget (tiktoken)

## Development

```bash
git clone https://github.com/VernonOY/context-distiller.git
cd context-distiller
uv sync --dev
uv run pytest --cov
```

## License

MIT

---

## Part of the Quant AI Toolkit

| Tool | Description | Status |
|------|-------------|--------|
| **[qtype](https://github.com/VernonOY/qtype)** | Quant code static analyzer | v0.1 |
| **[regime-lens](https://github.com/VernonOY/regime-lens)** | Factor regime analysis | v0.1 |
| **[backtest-debugger](https://github.com/VernonOY/backtest-debugger)** | Backtest observability | v0.1 |
| **context-distiller** | LLM quant context manager | v0.1 |
| **paper2alpha** | Paper-to-factor pipeline | Planned |
| **agent-risk-harness** | Agent risk sandbox | Planned |
| **replicalpha** | Full replication agent | Planned |
