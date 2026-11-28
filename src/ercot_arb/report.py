"""Reproducible summaries of a dispatch and settlement ledger.

Annual figures are the arithmetic mean of the included calendar-year totals.
The caller is responsible for supplying complete years and a consistently sized
battery; the report does not extrapolate incomplete data.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED = {
    "timestamp_utc",
    "market_date",
    "hub",
    "strategy",
    "da_price",
    "rt_price",
    "da_mw",
    "actual_mw",
    "soc_mwh",
    "da_cash",
    "rt_cash",
    "wear",
    "net_pnl",
}


def summarize_ledger(ledger: pd.DataFrame, capacity_mw: float = 100.0) -> dict[str, pd.DataFrame]:
    """Return annual, downside, seasonal, and recourse-day summaries.

    Input cash values are total dollars. Outputs normalize all cash and P&L
    by capacity_mw. Wear is a positive cost. Dates are local delivery dates.
    """
    missing = REQUIRED.difference(ledger.columns)
    if missing:
        raise ValueError(f"Missing ledger columns: {', '.join(sorted(missing))}")
    if ledger.empty:
        raise ValueError("Cannot summarize an empty ledger")
    if not np.isfinite(capacity_mw) or capacity_mw <= 0:
        raise ValueError("capacity_mw must be positive and finite")
    data = ledger.copy()
    data[["da_cash", "rt_cash", "wear", "net_pnl"]] /= capacity_mw
    data["market_date"] = pd.to_datetime(data["market_date"], errors="raise")
    if data["market_date"].isna().any():
        raise ValueError("market_date must not contain missing values")
    data["year"] = data["market_date"].dt.year
    keys = ["hub", "strategy"]
    daily = data.groupby(keys + ["market_date"], as_index=False, dropna=False)[
        ["da_cash", "rt_cash", "wear", "net_pnl"]
    ].sum()
    daily["recourse_less_wear"] = daily["rt_cash"] - daily["wear"]
    annual = data.groupby(keys + ["year"], as_index=False, dropna=False)["net_pnl"].sum()
    annual = annual.rename(columns={"net_pnl": "pnl_per_mw"})
    benchmarks = {
        "ranked_da": "oracle_da",
        "forecast_da": "oracle_da",
        "rt_only": "oracle_rt",
        "forecast_da_rt": "oracle",
        "oracle_da": "oracle_da",
        "oracle_rt": "oracle_rt",
        "oracle": "oracle",
    }
    annual["benchmark"] = annual["strategy"].map(benchmarks)
    oracle = annual[["hub", "strategy", "year", "pnl_per_mw"]].rename(
        columns={"strategy": "benchmark", "pnl_per_mw": "oracle_pnl_per_mw"}
    )
    annual = annual.merge(
        oracle, on=["hub", "benchmark", "year"], how="left", validate="many_to_one"
    )
    annual["share_of_oracle"] = annual["pnl_per_mw"].div(
        annual["oracle_pnl_per_mw"].where(annual["oracle_pnl_per_mw"] > 0)
    )
    overall = annual.groupby(keys, as_index=False, dropna=False).agg(
        pnl_per_mw_year=("pnl_per_mw", "mean"),
        oracle_pnl_per_mw_year=("oracle_pnl_per_mw", "mean"),
        years=("year", "nunique"),
    )
    overall["share_of_oracle"] = overall["pnl_per_mw_year"].div(
        overall["oracle_pnl_per_mw_year"].where(overall["oracle_pnl_per_mw_year"] > 0)
    )

    def downside(group: pd.DataFrame) -> pd.Series:
        values = group["net_pnl"].sort_values(ascending=False)
        return pd.Series(
            {
                "days": len(values),
                "negative_day_share": (values < 0).mean(),
                "worst_day_pnl": values.min(),
                "total_pnl": values.sum(),
                "ex_top_five_day_pnl": values.iloc[5:].sum(),
                "top_five_day_pnl": values.iloc[:5].sum(),
            }
        )

    downside_table = daily.groupby(keys, dropna=False)[["net_pnl"]].apply(downside).reset_index()
    month = data["market_date"].dt.month
    data["season"] = np.select(
        [month.isin([12, 1, 2]), month.isin([3, 4, 5]), month.isin([6, 7, 8])],
        ["winter", "spring", "summer"],
        default="fall",
    )
    seasonal = data.groupby(keys + ["year", "season"], as_index=False, dropna=False)[
        ["da_cash", "rt_cash", "wear", "net_pnl"]
    ].sum()
    events = []
    for label, start, end in [
        ("Winter Storm Heather (Jan 13–17, 2024)", "2024-01-13", "2024-01-17"),
        ("RTC+B launch onward (Dec 5–31, 2025)", "2025-12-05", "2025-12-31"),
    ]:
        window = daily.loc[daily.market_date.between(start, end)]
        if not window.empty:
            event = window.groupby(keys, as_index=False)[
                ["da_cash", "rt_cash", "wear", "net_pnl"]
            ].sum()
            event.insert(0, "event", label)
            events.append(event)
    event_table = (
        pd.concat(events, ignore_index=True)
        if events
        else pd.DataFrame(columns=["event", *keys, "da_cash", "rt_cash", "wear", "net_pnl"])
    )
    comparisons = []
    for left, right in [("forecast_da_rt", "forecast_da"), ("forecast_da_rt", "rt_only")]:
        lhs = daily.loc[daily.strategy.eq(left), ["hub", "market_date", "net_pnl"]]
        rhs = daily.loc[daily.strategy.eq(right), ["hub", "market_date", "net_pnl"]]
        paired = lhs.merge(
            rhs, on=["hub", "market_date"], suffixes=("_left", "_right"), validate="one_to_one"
        )
        if not paired.empty:
            paired["difference"] = paired.net_pnl_left - paired.net_pnl_right
            summary = paired.groupby("hub", as_index=False).agg(
                matched_days=("difference", "size"),
                incremental_pnl=("difference", "sum"),
                positive_day_share=("difference", lambda x: (x > 0).mean()),
                ex_top_five_incremental_pnl=("difference", lambda x: x.sum() - x.nlargest(5).sum()),
                ex_bottom_five_incremental_pnl=(
                    "difference",
                    lambda x: x.sum() - x.nsmallest(5).sum(),
                ),
                median_day=("difference", "median"),
                worst_day=("difference", "min"),
                best_day=("difference", "max"),
                skew=("difference", "skew"),
            )
            summary.insert(1, "comparison", f"{left} minus {right}")
            comparisons.append(summary)
    comparison_table = (
        pd.concat(comparisons, ignore_index=True)
        if comparisons
        else pd.DataFrame(
            columns=[
                "hub",
                "comparison",
                "matched_days",
                "incremental_pnl",
                "positive_day_share",
                "ex_top_five_incremental_pnl",
                "ex_bottom_five_incremental_pnl",
                "median_day",
                "worst_day",
                "best_day",
                "skew",
            ]
        )
    )
    # Stable date ordering resolves equal-value ties reproducibly.
    ordered = daily.sort_values(keys + ["market_date"], kind="stable")
    extremes = []
    for _, group in ordered.groupby(keys, dropna=False, sort=True):
        for label, idx in [
            ("best", group["recourse_less_wear"].idxmax()),
            ("worst", group["recourse_less_wear"].idxmin()),
        ]:
            row = group.loc[idx].copy()
            row["recourse_day"] = label
            extremes.append(row)
    recourse = pd.DataFrame(extremes).reset_index(drop=True)
    return {
        "annual": annual,
        "overall": overall,
        "downside": downside_table,
        "seasonal": seasonal,
        "events": event_table,
        "comparisons": comparison_table,
        "recourse_days": recourse,
        "daily": daily,
    }


def _markdown(frame: pd.DataFrame) -> str:
    """Render a compact Markdown table without the optional tabulate package."""
    formatted = frame.copy()
    for col in formatted:
        if pd.api.types.is_datetime64_any_dtype(formatted[col]):
            formatted[col] = formatted[col].dt.strftime("%Y-%m-%d")
        elif pd.api.types.is_float_dtype(formatted[col]):
            formatted[col] = formatted[col].map(lambda x: "—" if pd.isna(x) else f"{x:,.2f}")
    formatted = formatted.fillna("—").astype(str)

    def row(values):
        return "| " + " | ".join(str(x).replace("|", "\\|") for x in values) + " |"

    return "\n".join(
        [
            row(formatted.columns),
            row(["---"] * len(formatted.columns)),
            *(row(values) for values in formatted.itertuples(index=False, name=None)),
        ]
    )


def write_report(
    ledger: pd.DataFrame, output_path: str | Path, capacity_mw: float = 100.0
) -> dict[str, pd.DataFrame]:
    """Write the report and return the underlying, unrounded tables."""
    tables = summarize_ledger(ledger, capacity_mw=capacity_mw)
    sections = [
        ("Annual results", "Each row is a calendar-year total in dollars per MW.", "annual"),
        (
            "Equal-year average",
            "Each calendar year receives equal weight. Oracle share is the ratio of mean totals.",
            "overall",
        ),
        (
            "Daily downside and concentration",
            "Days are local delivery dates. Ex-top-five removes the five highest daily P&L "
            "values within each hub and strategy across the full sample.",
            "downside",
        ),
        (
            "Seasonal results",
            "Winter is December–February, spring March–May, summer June–August, and fall "
            "September–November. Totals are grouped by the calendar year of delivery.",
            "seasonal",
        ),
        (
            "Selected event windows",
            "These totals describe fixed windows of local delivery dates.",
            "events",
        ),
        (
            "Matched daily comparisons",
            "Differences sum matched local delivery dates. Combined dispatch minus RT-only "
            "isolates the DA commitment contribution when physical dispatch is identical. "
            "Ex-top-five excludes the five largest gains and ex-bottom-five the five largest "
            "losses in each paired comparison. Negative skew means rare large losses.",
            "comparisons",
        ),
        (
            "Recourse-day attribution",
            "Best and worst days rank real-time settlement less wear. The table also shows "
            "day-ahead cash and net P&L.",
            "recourse_days",
        ),
    ]
    lines = [
        "# Battery arbitrage results",
        "",
        "Cash and P&L are dollars per MW of battery power. DA strategies use oracle_da, "
        "RT-only uses oracle_rt, and combined dispatch uses oracle. Oracle shares require "
        "a positive matching oracle P&L. Partial years are reported at their observed value.",
        "",
    ]
    for heading, note, key in sections:
        lines.extend([f"## {heading}", "", note, "", _markdown(tables[key]), ""])
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    tables["daily"].to_csv(path.with_name(path.stem + "_daily.csv"), index=False)
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--output", type=Path, default=Path("outputs/results.md"))
    args = parser.parse_args()
    write_report(pd.read_csv(args.ledger), args.output)
    print(f"Wrote {args.output} and its daily CSV")


if __name__ == "__main__":
    main()
