"""Load the replay's interval ledger into DuckDB and report historical daily tail risk."""

import argparse
import math
from pathlib import Path

import duckdb
import numpy as np

SQL = Path(__file__).with_name("sql")
POLICIES = {
    "ranked_da": "Ranked day-ahead",
    "forecast_da": "Optimized day-ahead",
    "rt_only": "Real-time only",
    "forecast_da_rt": "Day-ahead + real-time",
}
DESK_QUERIES = ("worst_days", "monthly_pnl", "settlement_contribution")


def query(db, name, parameters=()):
    return db.execute((SQL / f"{name}.sql").read_text(encoding="utf-8"), parameters)


def load_ledger(db, ledger: Path) -> int:
    db.begin()
    try:
        db.execute(
            """
            CREATE OR REPLACE TABLE interval_ledger AS
            SELECT * FROM read_csv(?, header = true, types = {
                'timestamp_utc': 'TIMESTAMPTZ', 'market_date': 'DATE',
                'hub': 'VARCHAR', 'strategy': 'VARCHAR', 'da_cash': 'DOUBLE',
                'rt_cash': 'DOUBLE', 'wear': 'DOUBLE', 'net_pnl': 'DOUBLE'
            })
            """,
            [str(ledger)],
        )
        rows, valid = db.execute(
            """
            SELECT COUNT(*), COUNT(*) FILTER (
                WHERE timestamp_utc IS NOT NULL AND market_date IS NOT NULL
                  AND hub IS NOT NULL AND strategy IS NOT NULL
                  AND isfinite(da_cash) AND isfinite(rt_cash)
                  AND isfinite(wear) AND isfinite(net_pnl)
            )
            FROM interval_ledger
            """
        ).fetchone()
        if not rows or valid != rows:
            raise ValueError("Ledger is empty or contains missing keys or invalid cash amounts")
        duplicate = db.execute(
            """
            SELECT 1 FROM interval_ledger
            GROUP BY hub, strategy, timestamp_utc
            HAVING COUNT(*) > 1 LIMIT 1
            """
        ).fetchone()
        if duplicate:
            raise ValueError("Duplicate ledger interval for the same hub and strategy")
        db.execute(
            "CREATE UNIQUE INDEX interval_key ON interval_ledger (hub, strategy, timestamp_utc)"
        )
        query(db, "daily_pnl")
    except Exception:
        db.rollback()
        raise
    db.commit()
    return rows


def risk_table(risk) -> str:
    def dollars(value):
        return f"${value:,.2f}" if value >= 0 else f"-${abs(value):,.2f}"

    rows = [
        "| Hub | Policy | P05 | Median | P95 | 95% VaR | 95% expected shortfall |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in risk.itertuples():
        hub = row.hub.removeprefix("HB_").title()
        values = (row.p05, row.p50, row.p95, row.var_95, row.es_95)
        cells = " | ".join(map(dollars, values))
        rows.append(f"| {hub} | {POLICIES[row.strategy]} | {cells} |")
    return "\n".join(rows)


def plot_histograms(daily, risk, path: Path) -> None:
    from matplotlib import pyplot as plt
    from matplotlib.ticker import StrMethodFormatter

    hubs = sorted(daily.hub.unique())
    bins = np.histogram_bin_edges(daily.pnl_per_mw, bins=64)
    fig, axes = plt.subplots(len(hubs), len(POLICIES), figsize=(13, 2.25 * len(hubs)),
                             squeeze=False, sharex=True, sharey=True, layout="constrained")
    for row, hub in enumerate(hubs):
        for column, (strategy, label) in enumerate(POLICIES.items()):
            ax = axes[row, column]
            series = daily.loc[(daily.hub == hub) & (daily.strategy == strategy), "pnl_per_mw"]
            threshold = risk.loc[(risk.hub == hub) & (risk.strategy == strategy), "p05"]
            if len(series):
                ax.hist(series, bins=bins, color="#246b94")
                ax.axvline(threshold.iloc[0], color="#994223", linewidth=1.3)
            ax.set_yscale("log")
            ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            if row == 0:
                ax.set_title(label, fontsize=10)
            if column == 0:
                ax.set_ylabel(hub.removeprefix("HB_").title())
    fig.suptitle("Daily net P&L by ERCOT hub and policy", fontsize=15)
    fig.supxlabel("USD per MW of capacity · Rust line marks the 5th percentile")
    fig.supylabel("Delivery days (log scale)")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--database", type=Path, default=Path("outputs/settlement.duckdb"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/risk"))
    parser.add_argument("--capacity-mw", type=float, default=100.0)
    args = parser.parse_args()
    if not math.isfinite(args.capacity_mw) or args.capacity_mw <= 0:
        parser.error("--capacity-mw must be positive and finite")

    args.database.parent.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(args.database), config={"TimeZone": "UTC"}) as db:
        rows = load_ledger(db, args.ledger)
        risk = query(db, "daily_risk", [args.capacity_mw]).df()
        daily = db.execute(
            """
            SELECT hub, strategy, net_pnl / ? AS pnl_per_mw
            FROM daily_pnl WHERE strategy IN (?, ?, ?, ?)
            """,
            [args.capacity_mw, *POLICIES],
        ).df()
        if risk.empty:
            raise ValueError("Ledger has no results for the four trading policies")
        for name in DESK_QUERIES:
            query(db, name).df().to_csv(args.output_dir / f"{name}.csv", index=False)

    risk.to_csv(args.output_dir / "daily_risk.csv", index=False)
    table = risk_table(risk)
    (args.output_dir / "daily_risk.md").write_text(table + "\n", encoding="utf-8")
    plot_histograms(daily, risk, args.output_dir / "daily-pnl-distributions.png")
    print(f"Stored {rows:,} intervals in {args.database}\n\n{table}")


if __name__ == "__main__":
    main()
