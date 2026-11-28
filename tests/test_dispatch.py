from itertools import product

import numpy as np
import pytest
from scipy.optimize import linprog

from ercot_arb.dispatch import (
    Battery,
    Dispatch,
    _optimize_grid,
    _optimize_linear,
    optimize,
    ranked_heuristic,
    repeat_hourly,
    settlement,
    validate,
)


def test_two_interval_cycle_accounts_for_efficiency_and_wear():
    model = Battery()
    plan = optimize([10, 100], model)
    np.testing.assert_allclose(plan.charge_mw, [100, 0], atol=1e-8)
    np.testing.assert_allclose(plan.discharge_mw, [0, 90], atol=1e-8)
    np.testing.assert_allclose(plan.soc_mwh, [25 * model.efficiency, 0], atol=1e-8)
    assert settlement([10, 100], [11, 120], plan.net_mw, plan).net_pnl.sum() == pytest.approx(
        1887.5
    )


def test_negative_single_interval_cannot_consume_energy_by_cycling():
    plan = optimize([-200])
    assert plan.charge_mw[0] == pytest.approx(0)
    assert plan.discharge_mw[0] == pytest.approx(0)


@pytest.mark.parametrize("prices", [[-140, -70, -100, 200], [-45, 0, 20, 0], [0, 0, 0, 0]])
def test_objective_matches_enumerating_all_direction_patterns(prices):
    model = Battery(100, 70)
    dt = 0.5
    n = len(prices)
    objective = dt * np.r_[prices, model.wear_per_mwh - np.asarray(prices)]
    cumulative = np.tril(np.ones((n, n)))
    inventory = dt * np.c_[cumulative * model.efficiency, -cumulative / model.efficiency]
    mode_optima = []
    for charging in product([False, True], repeat=n):
        bounds = [(0, model.power_mw if active else 0) for active in charging]
        bounds += [(0, 0 if active else model.power_mw) for active in charging]
        result = linprog(
            objective,
            A_ub=np.r_[inventory, -inventory],
            b_ub=np.r_[np.full(n, model.energy_mwh), np.zeros(n)],
            A_eq=inventory[[-1]],
            b_eq=[0],
            bounds=bounds,
            method="highs",
        )
        assert result.success
        mode_optima.append(result.fun)
    actual = optimize(prices, model, interval_hours=dt)
    validate(actual, model)
    assert objective @ np.r_[actual.charge_mw, actual.discharge_mw] == pytest.approx(
        min(mode_optima)
    )


def test_boundary_inventory_can_be_nonzero():
    plan = optimize([0, 10], initial_soc=10, terminal_soc=15)
    validate(plan, terminal_soc=15)
    assert plan.initial_soc == 10
    assert plan.soc_mwh[-1] == pytest.approx(15)


def test_ranked_heuristic_preserves_inventory_capacity_on_expansion():
    model = Battery(100, 190)
    plan = ranked_heuristic([-50, -20, -30, 110, 100, 120], model)
    quarter_hour = repeat_hourly(plan)
    validate(quarter_hour, model)
    assert quarter_hour.soc_mwh.max() == pytest.approx(190)
    np.testing.assert_allclose(quarter_hour.soc_mwh[3::4], plan.soc_mwh)
    np.testing.assert_allclose(
        quarter_hour.net_mw.reshape(-1, 4), np.repeat(plan.net_mw[:, None], 4, axis=1)
    )
    assert quarter_hour.discharge_mw.sum() == pytest.approx(0.9 * quarter_hour.charge_mw.sum())


def test_settlement_uses_actual_charge_and_discharge_with_signed_rt_deviations():
    actual = optimize([0, 100])
    ledger = settlement([20, 40], [-10, 100], [-80, 80], actual)
    np.testing.assert_allclose(ledger.deviation_mw, [-20, 10])
    np.testing.assert_allclose(ledger.da_cash, [-400, 800])
    np.testing.assert_allclose(ledger.rt_cash, [50, 250])
    np.testing.assert_allclose(ledger.wear, [0, 112.5])
    np.testing.assert_allclose(ledger.net_pnl, [-350, 937.5])


def test_validation_rejects_simultaneous_dispatch():
    dispatch = Dispatch(np.array([10.0]), np.array([9.0]), np.array([0.0]), 0.25)
    with pytest.raises(ValueError, match="same interval"):
        validate(dispatch)


@pytest.mark.parametrize("wear", [0, 5])
def test_grid_matches_mixed_integer_optimization_at_arbitrary_boundaries(wear):
    model = Battery(100, 111.75, 0.90, wear)
    random = np.random.default_rng(17)
    for _ in range(8):
        prices = random.choice([-200, -81, -45, -30, 0, 50, 70], size=12)
        dt, initial, terminal = 0.25, 31.114, 74.213
        exact = _optimize_linear(prices, model, dt, initial, terminal)
        grid = _optimize_grid(prices, model, dt, initial, terminal)
        assert grid is not None
        validate(grid, model, terminal)
        exact_profit = (prices @ exact.net_mw - wear * exact.discharge_mw.sum()) * dt
        grid_profit = (prices @ grid.net_mw - wear * grid.discharge_mw.sum()) * dt
        assert grid_profit == pytest.approx(exact_profit, abs=1e-6)


def test_unsupported_grid_uses_mixed_integer_solver():
    model = Battery(round_trip_efficiency=0.91234, wear_per_mwh=0)
    prices = np.asarray([-200, 200])
    assert _optimize_grid(prices, model, 0.25, 0, 0) is None
    plan = optimize(prices, model)
    assert plan.discharge_mw[1] == pytest.approx(100 * model.round_trip_efficiency)
