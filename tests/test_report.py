import pandas as pd
import pytest

from ercot_arb.report import summarize_ledger, write_report


def ledger():
    rows = []
    for date, strategy, pnl in [
        ("2024-01-14", "forecast_da", 100),
        ("2024-01-14", "forecast_da_rt", 300),
        ("2024-01-14", "rt_only", 250),
        ("2024-01-14", "oracle_da", 200),
        ("2024-01-14", "oracle", 400),
        ("2025-12-05", "forecast_da", -50),
        ("2025-12-05", "forecast_da_rt", 100),
        ("2025-12-05", "rt_only", 80),
        ("2025-12-05", "oracle_da", 100),
        ("2025-12-05", "oracle", 200),
    ]:
        rows.append(
            dict(
                timestamp_utc=date,
                market_date=date,
                hub="H",
                strategy=strategy,
                da_price=0,
                rt_price=0,
                da_mw=0,
                actual_mw=0,
                soc_mwh=0,
                da_cash=0,
                rt_cash=pnl + 10,
                wear=10,
                net_pnl=pnl,
            )
        )
    return pd.DataFrame(rows)


def test_benchmarks_pairs_and_events(tmp_path):
    result = write_report(ledger(), tmp_path / "report.md", capacity_mw=100)
    combined = result["overall"].set_index("strategy").loc["forecast_da_rt"]
    assert combined.pnl_per_mw_year == 2
    assert combined.share_of_oracle == pytest.approx(2 / 3)
    da = result["overall"].set_index("strategy").loc["forecast_da"]
    assert da.share_of_oracle == pytest.approx(1 / 6)
    pair = result["comparisons"].set_index("comparison").loc["forecast_da_rt minus rt_only"]
    assert pair.incremental_pnl == pytest.approx(0.7)
    assert pair.matched_days == 2
    assert pair.worst_day == pytest.approx(0.2)
    assert pair.best_day == pytest.approx(0.5)
    assert len(result["events"]) == 10
    assert (tmp_path / "report_daily.csv").exists()
    assert "Matched daily comparisons" in (tmp_path / "report.md").read_text(encoding="utf-8")


def test_requires_valid_capacity_and_columns():
    with pytest.raises(ValueError, match="capacity_mw"):
        summarize_ledger(ledger(), 0)
    with pytest.raises(ValueError, match="Missing ledger columns"):
        summarize_ledger(pd.DataFrame())
