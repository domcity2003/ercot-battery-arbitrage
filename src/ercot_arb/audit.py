"""Reconcile the saved historical ledger against physics and cash-flow identities."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ercot_arb.dispatch import TOLERANCE, Battery
from ercot_arb.forecast import MARKET_TZ

BENCHMARKS = {
    "ranked_da": "oracle_da",
    "forecast_da": "oracle_da",
    "rt_only": "oracle_rt",
    "forecast_da_rt": "oracle",
}


def _close(actual, expected, label: str, atol: float = TOLERANCE) -> None:
    if not np.allclose(actual, expected, atol=atol, rtol=0):
        raise ValueError(f"Ledger does not reconcile: {label}")


def audit_ledger(ledger: pd.DataFrame, battery: Battery) -> None:
    keys = ["hub", "strategy", "market_date"]
    data = ledger.sort_values([*keys, "timestamp_utc"])
    if data.empty or data.duplicated([*keys, "timestamp_utc"]).any():
        raise ValueError("Expected a nonempty ledger with unique hub/strategy/interval keys")
    local = data.timestamp_utc.dt.tz_convert(MARKET_TZ)
    if not local.dt.tz_localize(None).dt.normalize().equals(data.market_date):
        raise ValueError("Market dates disagree with interval timestamps")

    groups = data.groupby(keys, sort=False, observed=True)
    counts = groups.size()
    clocks = pd.DatetimeIndex(counts.index.get_level_values("market_date"))
    end_ns = (clocks + pd.offsets.Day(1)).tz_localize(MARKET_TZ).as_unit("ns").asi8
    start_ns = clocks.tz_localize(MARKET_TZ).as_unit("ns").asi8
    quarter_ns = 15 * 60 * 10**9
    day_length = (end_ns - start_ns) // quarter_ns
    timeline = pd.DatetimeIndex(data.timestamp_utc).as_unit("ns").asi8
    within_day = ~data[keys].ne(data[keys].shift()).any(axis=1).to_numpy()[1:]
    if not np.array_equal(counts, day_length) or np.any(
        np.diff(timeline)[within_day] != quarter_ns
    ):
        raise ValueError("Each strategy/hub/date must contain all consecutive delivery intervals")

    charge, discharge, soc = data.charge_mw, data.discharge_mw, data.soc_mwh
    limits = (
        charge.between(-TOLERANCE, battery.power_mw + TOLERANCE)
        & discharge.between(-TOLERANCE, battery.power_mw + TOLERANCE)
        & soc.between(-TOLERANCE, battery.energy_mwh + TOLERANCE)
        & data.da_mw.abs().le(battery.power_mw + TOLERANCE)
        & np.minimum(charge, discharge).le(TOLERANCE)
    )
    if not limits.all():
        raise ValueError("Power, capacity or direction limits violated")
    change = soc - groups.soc_mwh.shift(fill_value=0)
    _close(change, (charge * battery.efficiency - discharge / battery.efficiency) / 4, "SOC")
    _close(groups.soc_mwh.last(), 0, "end-of-day SOC")
    da_variation = data.groupby(
        ["hub", "strategy", data.timestamp_utc.dt.floor("h")], observed=True
    ).da_mw.nunique()
    if not da_variation.eq(1).all():
        raise ValueError("A DA position changed during its delivery hour")
    _close(data.actual_mw, discharge - charge, "signed dispatch")
    _close(data.da_cash, data.da_mw * data.da_price / 4, "DA cash")
    _close(data.rt_cash, (data.actual_mw - data.da_mw) * data.rt_price / 4, "RT cash")
    _close(data.wear, discharge * battery.wear_per_mwh / 4, "wear")
    _close(data.net_pnl, data.da_cash + data.rt_cash - data.wear, "net P&L")

    daily = groups.net_pnl.sum().unstack("strategy")
    expected = set(BENCHMARKS) | set(BENCHMARKS.values())
    if set(daily.columns) != expected or daily.isna().any(axis=None):
        raise ValueError("Expected all strategies and matching oracles for each hub/day")
    for strategy, oracle in BENCHMARKS.items():
        if (daily[strategy] - daily[oracle]).gt(1e-5).any():
            raise ValueError(f"{strategy} exceeded {oracle} on at least one hub/day")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--wear", type=float, default=5.0)
    args = parser.parse_args()
    ledger = pd.read_csv(args.ledger, parse_dates=["timestamp_utc", "market_date"])
    audit_ledger(ledger, Battery(wear_per_mwh=args.wear))
    print(f"Reconciled {len(ledger):,} interval rows against physical and settlement rules.")


if __name__ == "__main__":
    main()
