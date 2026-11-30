"""Embed daily results and selected quarter-hour tail days in the Power BI project."""

import argparse
import base64
from pathlib import Path
import zlib

import numpy as np
import pandas as pd

POLICIES = {
    "ranked_da": "Ranked day-ahead",
    "forecast_da": "Optimized day-ahead",
    "rt_only": "Real-time only",
    "forecast_da_rt": "Day-ahead + real-time",
}
DATE_KEYS = ["hub", "market_date"]
CASH = ["da_cash", "rt_cash", "wear", "net_pnl"]


def expression(name: str, frame: pd.DataFrame) -> str:
    compressor = zlib.compressobj(wbits=-15)
    data = frame.to_csv(index=False, lineterminator="\r\n").encode("utf-8")
    encoded = base64.b64encode(compressor.compress(data) + compressor.flush()).decode("ascii")
    return f'expression {name} = "{encoded}"\n'


def published_names(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.assign(
        hub=frame.hub.str.removeprefix("HB_").str.title(),
        strategy=frame.strategy.map(POLICIES),
    )


def build(ledger_path: Path, daily_path: Path, destination: Path) -> None:
    daily = pd.read_csv(daily_path, usecols=[*DATE_KEYS, "strategy", *CASH])
    daily = daily[daily.strategy.isin(POLICIES)].copy()
    keys = [*DATE_KEYS, "strategy"]
    if daily.empty or daily.duplicated(keys).any():
        raise ValueError("Expected one daily result per hub, policy and delivery date")

    pair = daily.pivot(index=DATE_KEYS, columns="strategy", values="net_pnl")
    leg = pair["forecast_da_rt"] - pair["rt_only"]
    tails = set()
    for _, values in leg.groupby(level="hub", sort=True):
        tails.update(values.nsmallest(5).index)
        tails.update(values.nlargest(5).index)
    daily["da_leg_delta"] = leg.reindex(pd.MultiIndex.from_frame(daily[DATE_KEYS])).to_numpy()
    daily.loc[daily.strategy.ne("forecast_da_rt"), "da_leg_delta"] = np.nan
    daily["trace_available"] = [
        "Yes" if pair in tails else "No"
        for pair in daily[DATE_KEYS].itertuples(index=False, name=None)
    ]

    interval_fields = [
        *keys, "timestamp_utc", "da_price", "rt_price", "da_mw", "actual_mw",
        "soc_mwh", *CASH,
    ]
    chunks = []
    for block in pd.read_csv(ledger_path, usecols=interval_fields, chunksize=100_000):
        mask = pd.MultiIndex.from_frame(block[DATE_KEYS]).isin(tails) & block.strategy.isin(POLICIES)
        chunks.append(block.loc[mask, interval_fields])
    intervals = pd.concat(chunks, ignore_index=True)
    observed = intervals.groupby(keys)[CASH].sum().sort_index()
    expected = daily[daily.trace_available.eq("Yes")].set_index(keys)[CASH].sort_index() * 100
    if not observed.index.equals(expected.index) or not np.allclose(observed, expected, rtol=0, atol=0.005):
        raise ValueError("Interval cash does not reconcile to the daily results for the 100 MW battery")
    if intervals.duplicated([*keys, "timestamp_utc"]).any():
        raise ValueError("Duplicate quarter hour in the tail-day extract")
    intervals["timestamp_utc"] = pd.to_datetime(intervals.timestamp_utc, utc=True).dt.strftime("%Y-%m-%d %H:%M")

    daily_columns = [
        *keys, *CASH, "da_leg_delta", "trace_available",
    ]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        expression("DailySnapshot", published_names(daily[daily_columns]))
        + "\n"
        + expression("IntervalSnapshot", published_names(intervals[interval_fields])),
        encoding="utf-8",
    )
    print(f"{len(daily):,} policy-days and {len(intervals):,} settlement intervals on {len(tails)} hub-days")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--daily", type=Path, default=Path("outputs/results_daily.csv"))
    parser.add_argument("--output", type=Path, default=Path("power-bi/ERCOT Tail Replay.SemanticModel/definition/expressions.tmdl"))
    args = parser.parse_args()
    build(args.ledger, args.daily, args.output)


if __name__ == "__main__":
    main()
