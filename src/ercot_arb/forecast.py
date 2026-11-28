"""Price forecasts with explicit information cutoffs."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

MARKET_TZ = "America/Chicago"


def day_ahead_forecast(history: pd.Series, delivery_hours: pd.DatetimeIndex) -> np.ndarray:
    """Predict each delivery hour using the last eight weeks of comparable DA hours.

    Read only complete operating days through D-2. The D-1 10:00 Central
    decision has no access to the forthcoming D trade date's DA clearing.
    History is an archive proxy for previously posted prices.
    """
    target_local = delivery_hours.tz_convert(MARKET_TZ)
    day = target_local[0].date()
    first_date = day - timedelta(days=57)
    last_date = day - timedelta(days=1)
    start = market_midnight(first_date).tz_convert("UTC")
    end = market_midnight(last_date).tz_convert("UTC")
    eligible = history.loc[(history.index >= start) & (history.index < end)]
    expected = pd.date_range(start, end, freq="h", inclusive="left")
    if not eligible.index.equals(expected):
        raise ValueError(f"Incomplete 56-day DA history before {day}")
    local = eligible.index.tz_convert(MARKET_TZ)
    comparable = eligible[(local.dayofweek >= 5) == (target_local[0].dayofweek >= 5)]
    profile = comparable.groupby(comparable.index.tz_convert(MARKET_TZ).hour).median()
    forecast = profile.reindex(target_local.hour).to_numpy(dtype=float)
    if not np.isfinite(forecast).all():
        raise ValueError(f"Incomplete DA forecast profile for {day}")
    return forecast


def market_midnight(day: date) -> pd.Timestamp:
    return pd.Timestamp(day, tz=MARKET_TZ)


def real_time_forecast(
    cleared_da: np.ndarray,
    realized_rt: np.ndarray,
    step: int,
    *,
    lag_steps: int = 2,
) -> np.ndarray:
    """Use cleared DA and a decaying estimate of the observed RT basis.

    A two-step lag means the newest included quarter ended 15 minutes
    before the decision. Archive vintages and actual posting times are unavailable.
    """
    if lag_steps < 1 or len(cleared_da) != len(realized_rt) or not 0 <= step < len(cleared_da):
        raise ValueError("Invalid RT price horizon or observation lag")
    observed_end = max(0, step - lag_steps + 1)
    first = max(0, observed_end - 4)
    if observed_end == first:
        return cleared_da[step:].copy()
    residual = realized_rt[first:observed_end] - cleared_da[first:observed_end]
    # Two-hour half life, applied to the residual's age from last delivery start.
    quarter_hours = np.arange(step, len(cleared_da)) - (observed_end - 1)
    return cleared_da[step:] + np.median(residual) * np.exp2(-quarter_hours / 8)
