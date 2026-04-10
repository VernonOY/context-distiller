"""End-to-end CLI tests for context-distiller."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from context_distiller.cli.main import cli


def _create_knowledge_base(base: Path) -> Path:
    """Create a minimal knowledge_base fixture."""
    kb = base / "knowledge_base"
    api_dir = kb / "api_docs"
    api_dir.mkdir(parents=True)
    (api_dir / "adapter.md").write_text(
        "# DataAdapter API\n\nget_price(symbols, start_date, end_date)\n\n"
        "Retrieve daily OHLCV data for given stock symbols.",
        encoding="utf-8",
    )

    factor_dir = kb / "factor_registry"
    factor_dir.mkdir(parents=True)
    (factor_dir / "momentum.md").write_text(
        "# Factor: momentum_20d\n\n"
        "20-day momentum factor: close / close.shift(20) - 1\n\n"
        "IC_mean: 0.03",
        encoding="utf-8",
    )

    rules_dir = kb / "domain_rules"
    rules_dir.mkdir(parents=True)
    (rules_dir / "limit.md").write_text(
        "# 涨跌停规则\n\n主板 ±10%, ST ±5%, 科创板 ±20%",
        encoding="utf-8",
    )

    history_dir = kb / "research_history"
    history_dir.mkdir(parents=True)
    return kb


class TestCLI:
    def test_version(self) -> None:
        runner = CliRunner()
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_status_empty(self, tmp_path: Path) -> None:
        kb = _create_knowledge_base(tmp_path)
        runner = CliRunner()
        result = runner.invoke(cli, ["status", "--kb", str(kb), "--data-dir", str(tmp_path / "d")])
        assert result.exit_code == 0
        assert "0" in result.output

    def test_add_and_query_flow(self, tmp_path: Path) -> None:
        kb = _create_knowledge_base(tmp_path)
        data_dir = tmp_path / "data"
        runner = CliRunner()

        # Step 1: ingest
        result = runner.invoke(cli, ["add", "--kb", str(kb), "--data-dir", str(data_dir)])
        assert result.exit_code == 0
        assert "document" in result.output.lower() or "ingest" in result.output.lower()

        # Step 2: status should show chunks
        result = runner.invoke(cli, ["status", "--kb", str(kb), "--data-dir", str(data_dir)])
        assert result.exit_code == 0

        # Step 3: query
        result = runner.invoke(
            cli,
            ["query", "如何获取股票价格", "--kb", str(kb), "--data-dir", str(data_dir)],
        )
        assert result.exit_code == 0
        assert len(result.output) > 0

    def test_query_with_budget(self, tmp_path: Path) -> None:
        kb = _create_knowledge_base(tmp_path)
        data_dir = tmp_path / "data"
        runner = CliRunner()

        runner.invoke(cli, ["add", "--kb", str(kb), "--data-dir", str(data_dir)])
        result = runner.invoke(
            cli,
            [
                "query",
                "动量因子",
                "--kb",
                str(kb),
                "--data-dir",
                str(data_dir),
                "--budget",
                "100",
            ],
        )
        assert result.exit_code == 0

    def test_query_empty_index(self, tmp_path: Path) -> None:
        kb = _create_knowledge_base(tmp_path)
        data_dir = tmp_path / "data"
        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["query", "anything", "--kb", str(kb), "--data-dir", str(data_dir)],
        )
        assert result.exit_code == 0
        assert "no results" in result.output.lower() or result.output.strip() == ""
