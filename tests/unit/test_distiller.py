"""Tests for the Distiller facade."""

from __future__ import annotations

from pathlib import Path

import pytest

from context_distiller.core.distiller import Distiller
from context_distiller.core.models import Category


@pytest.fixture
def knowledge_dir(tmp_path: Path) -> Path:
    """Create a sample knowledge_base directory with fixture files."""
    kb = tmp_path / "knowledge_base"
    api_dir = kb / "api_docs"
    api_dir.mkdir(parents=True)
    (api_dir / "adapter.md").write_text(
        "# DataAdapter API\n\n"
        "## get_price(symbols, start_date, end_date, fields)\n\n"
        "Retrieve daily price data for given symbols.\n\n"
        "Returns pd.DataFrame with MultiIndex (date, symbol).",
        encoding="utf-8",
    )

    factor_dir = kb / "factor_registry"
    factor_dir.mkdir(parents=True)
    (factor_dir / "momentum.md").write_text(
        "# Factor: momentum_20d\n\n"
        "过去20个交易日收益率。\n\n"
        "## Formula\n\nclose / close.shift(20) - 1\n\n"
        "## Metrics\n\nIC_mean: 0.03, ICIR: 0.4",
        encoding="utf-8",
    )

    rules_dir = kb / "domain_rules"
    rules_dir.mkdir(parents=True)
    (rules_dir / "price_limit.md").write_text(
        "# 涨跌停规则\n\n主板涨跌幅限制 ±10%。\n\nST股票涨跌幅限制 ±5%。",
        encoding="utf-8",
    )

    history_dir = kb / "research_history"
    history_dir.mkdir(parents=True)
    (history_dir / "exp001.md").write_text(
        "# Experiment 001: 量价背离\n\n测试量价背离因子在2020-2024年的表现。\n\nIC=0.045",
        encoding="utf-8",
    )

    return kb


@pytest.fixture
def distiller(knowledge_dir: Path, tmp_path: Path) -> Distiller:
    return Distiller(knowledge_dir=knowledge_dir, data_dir=tmp_path / "data")


class TestDistiller:
    def test_add_and_query(self, distiller: Distiller) -> None:
        stats = distiller.ingest()
        assert stats["documents"] == 4
        assert stats["chunks"] > 0

        context = distiller.get_context(task="如何获取股票价格数据", token_budget=500)
        assert len(context) > 0
        assert "price" in context.lower() or "DataAdapter" in context

    def test_get_context_respects_budget(self, distiller: Distiller) -> None:
        distiller.ingest()
        context = distiller.get_context(task="动量因子", token_budget=50)
        assert len(context) < 2000

    def test_status(self, distiller: Distiller) -> None:
        status = distiller.status()
        assert status["total_chunks"] == 0
        assert set(status["categories"].keys()) == {
            "api_docs",
            "factor_registry",
            "domain_rules",
            "research_history",
        }

        distiller.ingest()
        status = distiller.status()
        assert status["total_chunks"] > 0

    def test_ingest_maps_directories_to_categories(self, distiller: Distiller) -> None:
        stats = distiller.ingest()
        assert stats["documents"] == 4

    def test_ingest_skips_unknown_directories(self, knowledge_dir: Path, tmp_path: Path) -> None:
        (knowledge_dir / "unknown_dir").mkdir()
        (knowledge_dir / "unknown_dir" / "file.md").write_text("ignored content")
        d = Distiller(knowledge_dir=knowledge_dir, data_dir=tmp_path / "data2")
        stats = d.ingest()
        assert stats["documents"] == 4

    def test_query_empty_index(self, distiller: Distiller) -> None:
        context = distiller.get_context(task="anything", token_budget=500)
        assert context == ""
