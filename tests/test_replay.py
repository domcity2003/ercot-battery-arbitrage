from datetime import date

import numpy as np
import pandas as pd
import pytest

from ercot_arb.audit import audit_ledger
from ercot_arb.demo import synthetic_day
from ercot_arb.dispatch import Battery
from ercot_arb.forecast import day_ahead_forecast
from ercot_arb.replay import replay_day, rolling_dispatch


@pytest.mark.parametrize(("date_", "quarters"), [(date(2024, 3, 10), 92), (date(2024, 11, 3), 100)])
def test_daylight_saving_and_settlement_identities(date_, quarters):
    prices, history = synthetic_day(date_)
    ledgers = {x["strategy"].iat[0]: x for x in replay_day(prices, history, Battery())}
    assert all(len(ledger) == quarters for ledger in ledgers.values())
    combined = ledgers["forecast_da_rt"]
    rt_only = ledgers["rt_only"]
    pd.testing.assert_series_equal(combined.actual_mw, rt_only.actual_mw)
    np.testing.assert_allclose(
        combined.net_pnl - rt_only.net_pnl,
        combined.da_mw * (combined.da_price - combined.rt_price) / 4,
        atol=1e-8,
    )
    for strategy, oracle in (
        ("forecast_da_rt", "oracle"),
        ("rt_only", "oracle_rt"),
        ("forecast_da", "oracle_da"),
        ("ranked_da", "oracle_da"),
    ):
        assert ledgers[strategy].net_pnl.sum() <= ledgers[oracle].net_pnl.sum() + 1e-7
    ledger = pd.concat(ledgers.values(), ignore_index=True).assign(hub="HB_SYNTHETIC")
    ledger["market_date"] = pd.to_datetime(ledger["market_date"])
    audit_ledger(ledger, Battery())
    ledger.loc[0, "rt_cash"] += 1.0
    with pytest.raises(ValueError, match="RT cash"):
        audit_ledger(ledger, Battery())


def test_future_da_and_rt_prices_do_not_change_prior_decisions():
    prices, history = synthetic_day(date(2024, 7, 1))
    hours = prices.index[::4]
    altered_history = pd.concat([history, pd.Series(25_000.0, index=hours)])
    altered_history.loc[history.index[-24:]] = 25_000.0
    np.testing.assert_array_equal(
        day_ahead_forecast(history, hours), day_ahead_forecast(altered_history, hours)
    )

    da, rt = prices.da.to_numpy(), prices.rt.to_numpy()
    original, original_forecast = rolling_dispatch(da, rt, Battery())
    modified_rt = rt.copy()
    modified_rt[47:] += 25_000
    modified, modified_forecast = rolling_dispatch(da, modified_rt, Battery())
    # At step 48 the quarter starting at step 47 has ended, but is not yet available.
    np.testing.assert_allclose(original.net_mw[:52], modified.net_mw[:52])
    np.testing.assert_allclose(original_forecast[:52], modified_forecast[:52])
