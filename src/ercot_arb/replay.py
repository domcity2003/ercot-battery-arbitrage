"""Run the chronological experiment and write its interval cash ledger."""

import argparse
import gzip
import shutil
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from ercot_arb.dispatch import (
    Battery,
    Dispatch,
    optimize,
    ranked_heuristic,
    repeat_hourly,
    settlement,
)
from ercot_arb.forecast import MARKET_TZ, day_ahead_forecast, market_midnight, real_time_forecast


def rolling_dispatch(
    da: np.ndarray,
    rt: np.ndarray,
    battery: Battery,
    *,
    lag_steps: int = 2,
    replan_steps: int = 4,
) -> tuple[Dispatch, np.ndarray]:
    """Commit the first elapsed hour of each remaining-day optimization."""
    charge, discharge, soc, predicted = (np.empty(len(da)) for _ in range(4))
    initial_soc = 0.0
    for step in range(0, len(da), replan_steps):
        stop = min(step + replan_steps, len(da))
        horizon = stop - step
        forecast = real_time_forecast(da, rt, step, lag_steps=lag_steps)
        plan = optimize(forecast, battery, initial_soc=initial_soc)
        charge[step:stop] = plan.charge_mw[:horizon]
        discharge[step:stop] = plan.discharge_mw[:horizon]
        soc[step:stop] = plan.soc_mwh[:horizon]
        predicted[step:stop] = forecast[:horizon]
        # HiGHS can return a value a few ulps outside a bound it treats as satisfied.
        initial_soc = float(np.clip(soc[stop - 1], 0.0, battery.energy_mwh))
    return Dispatch(charge, discharge, soc, 0.25), predicted


def replay_day(
    day: pd.DataFrame,
    hourly_history: pd.Series,
    battery: Battery,
    *,
    lag_steps: int = 2,
    replan_steps: int = 4,
) -> Iterator[pd.DataFrame]:
    da, rt = day["da"].to_numpy(), day["rt"].to_numpy()
    local_day = day.index[0].tz_convert(MARKET_TZ).date()
    next_day = local_day + timedelta(days=1)
    calendar = pd.date_range(
        market_midnight(local_day), market_midnight(next_day), freq="15min", inclusive="left"
    )
    if not day.index.equals(calendar.tz_convert("UTC")):
        raise ValueError(f"Incomplete quarter-hours for {local_day}")
    if not np.all(da.reshape(-1, 4) == da[::4, None]):
        raise ValueError(f"DA prices vary within an hour on {local_day}")

    predicted_da = day_ahead_forecast(hourly_history, day.index[::4])
    ranked = repeat_hourly(ranked_heuristic(predicted_da, battery))
    scheduled = repeat_hourly(optimize(predicted_da, battery, interval_hours=1.0))
    rolling, predicted_rt = rolling_dispatch(
        da, rt, battery, lag_steps=lag_steps, replan_steps=replan_steps
    )
    perfect_da = repeat_hourly(optimize(da[::4], battery, interval_hours=1.0))
    perfect_rt = optimize(rt, battery)
    perfect_basis = repeat_hourly(
        optimize(
            da[::4] - rt.reshape(-1, 4).mean(axis=1),
            replace(battery, wear_per_mwh=0.0),
            interval_hours=1.0,
        )
    )
    zero = np.zeros(len(day))
    plans = (
        ("ranked_da", ranked.net_mw, ranked),
        ("forecast_da", scheduled.net_mw, scheduled),
        ("rt_only", zero, rolling),
        ("forecast_da_rt", scheduled.net_mw, rolling),
        ("oracle_da", perfect_da.net_mw, perfect_da),
        ("oracle_rt", zero, perfect_rt),
        ("oracle", perfect_basis.net_mw, perfect_rt),
    )
    for name, commitment, physical in plans:
        ledger = settlement(da, rt, commitment, physical, battery)
        ledger["timestamp_utc"] = day.index
        ledger["market_date"] = local_day
        ledger["strategy"] = name
        ledger["da_forecast"] = np.repeat(predicted_da, 4)
        ledger["rt_forecast"] = predicted_rt if name in ("rt_only", "forecast_da_rt") else np.nan
        yield ledger.rename(columns={"commitment_mw": "da_mw", "net_mw": "actual_mw"})


def replay(
    prices: pd.DataFrame,
    years: list[int],
    battery: Battery,
    *,
    lag_steps: int = 2,
    replan_steps: int = 4,
) -> Iterator[pd.DataFrame]:
    if not years or len(set(years)) != len(years) or replan_steps < 1 or lag_steps < 1:
        raise ValueError("Specify distinct replay years, a positive cadence, and a positive lag")
    if prices.empty:
        raise ValueError("Price data is empty")
    if prices.duplicated(["timestamp_utc", "hub"]).any():
        raise ValueError("Duplicate hub/interval prices")
    if not np.isfinite(prices[["da", "rt"]].to_numpy()).all():
        raise ValueError("Missing or nonfinite market prices")
    for hub, series in prices.groupby("hub", sort=True):
        series = series.set_index("timestamp_utc").sort_index()
        hourly = series.loc[series.index.minute == 0, "da"]
        for year in sorted(years):
            selected = series.loc[series.index.tz_convert(MARKET_TZ).year == year]
            expected = pd.date_range(
                market_midnight(date(year, 1, 1)),
                market_midnight(date(year + 1, 1, 1)),
                freq="15min",
                inclusive="left",
            ).tz_convert("UTC")
            if not selected.index.equals(expected):
                raise ValueError(f"Incomplete delivery year {year} for {hub}")
            print(f"Replaying {hub} {year}", flush=True)
            for operating_day, day in selected.groupby(selected.index.tz_convert(MARKET_TZ).date):
                try:
                    frames = list(
                        replay_day(
                            day, hourly, battery, lag_steps=lag_steps, replan_steps=replan_steps
                        )
                    )
                except ValueError as error:
                    raise ValueError(
                        f"Replay failed for {hub} on {operating_day}: {error}"
                    ) from error
                ledger = pd.concat(frames, ignore_index=True)
                ledger["hub"] = hub
                yield ledger


def _write_hub(
    path: Path,
    prices: pd.DataFrame,
    years: list[int],
    battery: Battery,
    lag_steps: int,
    replan_steps: int,
    header: bool,
) -> None:
    blocks = replay(prices, years, battery, lag_steps=lag_steps, replan_steps=replan_steps)
    if path.suffix == ".gz":
        stream = gzip.open(path, "wt", encoding="utf-8", newline="", compresslevel=3)
    else:
        stream = path.open("w", encoding="utf-8", newline="")
    with stream:
        for idx, ledger in enumerate(blocks):
            ledger.to_csv(stream, index=False, header=header and idx == 0)


def write_ledger(
    prices: pd.DataFrame,
    years: list[int],
    battery: Battery,
    output: Path,
    *,
    lag_steps: int,
    replan_steps: int,
    workers: int,
) -> None:
    """Replay hubs independently, then assemble a sorted, atomic output."""
    if prices.empty or prices["hub"].isna().any() or workers < 1:
        raise ValueError("Replay needs named hubs and at least one worker")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix="replay-") as temp:
        jobs = [
            (
                Path(temp) / f"{idx}{output.suffix}",
                group,
                years,
                battery,
                lag_steps,
                replan_steps,
                idx == 0,
            )
            for idx, (_, group) in enumerate(prices.groupby("hub", sort=True))
        ]
        if workers == 1:
            for job in jobs:
                _write_hub(*job)
        else:
            with ProcessPoolExecutor(max_workers=min(len(jobs), workers)) as pool:
                for pending in [pool.submit(_write_hub, *job) for job in jobs]:
                    pending.result()
        assembled = Path(temp) / "ledger"
        with assembled.open("wb") as stream:
            for path, *_ in jobs:
                with path.open("rb") as part:
                    shutil.copyfileobj(part, stream)
        assembled.replace(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prices", type=Path, default=Path("data/prices.csv"))
    parser.add_argument("--years", type=int, nargs="+", default=[2024, 2025])
    parser.add_argument("--output", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--wear", type=float, default=5.0, help="USD per MWh discharged")
    parser.add_argument("--lag-steps", type=int, default=2)
    parser.add_argument("--replan-steps", type=int, default=4)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    prices = pd.read_csv(args.prices, parse_dates=["timestamp_utc"])
    prices["timestamp_utc"] = pd.to_datetime(prices["timestamp_utc"], utc=True)
    battery = Battery(wear_per_mwh=args.wear)
    write_ledger(
        prices,
        args.years,
        battery,
        args.output,
        lag_steps=args.lag_steps,
        replan_steps=args.replan_steps,
        workers=args.workers,
    )
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
