"""Run one synthetic operating day without downloading historical prices."""

from datetime import date

import numpy as np
import pandas as pd

from ercot_arb.dispatch import Battery
from ercot_arb.forecast import MARKET_TZ, market_midnight
from ercot_arb.replay import replay_day


def synthetic_day(day: date) -> tuple[pd.DataFrame, pd.Series]:
    stop = market_midnight(day)
    history_index = pd.date_range(stop - pd.DateOffset(days=60), stop, freq="h", inclusive="left")
    history = pd.Series(
        np.select([history_index.hour == 6, history_index.hour == 18], [0.0, 80.0], 25.0),
        index=history_index.tz_convert("UTC"),
    )
    index = pd.date_range(stop, stop + pd.DateOffset(days=1), freq="15min", inclusive="left")
    hour = index.tz_convert(MARKET_TZ).hour
    da = np.select([hour == 6, hour == 18], [0.0, 65.0], 25.0)
    rt = da + np.where(hour == 17, 125.0, -2.0)
    return pd.DataFrame({"da": da, "rt": rt}, index=index.tz_convert("UTC")), history


def main() -> None:
    prices, history = synthetic_day(date(2024, 11, 3))
    ledger = pd.concat(replay_day(prices, history, Battery()), ignore_index=True)
    print(f"Synthetic delivery day, {len(prices)} quarter-hours (Central fall-back)")
    totals = ledger.groupby("strategy")[["da_cash", "rt_cash", "wear", "net_pnl"]].sum()
    print(totals.to_string(float_format=lambda value: f"{value:,.2f}"))


if __name__ == "__main__":
    main()
