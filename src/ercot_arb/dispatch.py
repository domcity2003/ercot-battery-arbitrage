"""Battery dispatch and two-settlement accounting in MW, MWh, and USD."""

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix, diags, eye, hstack, vstack

FloatArray = NDArray[np.float64]
TOLERANCE = 1e-6


@dataclass(frozen=True)
class Battery:
    power_mw: float = 100.0
    energy_mwh: float = 200.0
    round_trip_efficiency: float = 0.90
    wear_per_mwh: float = 5.0

    def __post_init__(self) -> None:
        values = (self.power_mw, self.energy_mwh, self.round_trip_efficiency, self.wear_per_mwh)
        if not np.isfinite(values).all():
            raise ValueError("Battery parameters must be finite")
        if self.power_mw <= 0 or self.energy_mwh <= 0:
            raise ValueError("Battery power and energy must be positive")
        if not 0 < self.round_trip_efficiency <= 1 or self.wear_per_mwh < 0:
            raise ValueError("Efficiency must be in (0, 1] and wear must be nonnegative")

    @property
    def efficiency(self) -> float:
        return self.round_trip_efficiency**0.5


@dataclass(frozen=True)
class Dispatch:
    charge_mw: FloatArray
    discharge_mw: FloatArray
    soc_mwh: FloatArray
    interval_hours: float
    initial_soc: float = 0.0

    @property
    def net_mw(self) -> FloatArray:
        return self.discharge_mw - self.charge_mw


def _vector(values: ArrayLike, name: str) -> FloatArray:
    result = np.asarray(values, dtype=float)
    if result.ndim != 1 or result.size == 0 or not np.isfinite(result).all():
        raise ValueError(f"{name} must be a nonempty one-dimensional array of finite values")
    return result


def _interval_hours(value: float) -> None:
    if not np.isfinite(value) or value <= 0:
        raise ValueError("Interval length must be finite and positive")


def _soc_bound(value: float, battery: Battery) -> None:
    if not np.isfinite(value) or not 0 <= value <= battery.energy_mwh:
        raise ValueError("Boundary state of charge must be within battery capacity")


def validate(
    dispatch: Dispatch, battery: Battery = Battery(), terminal_soc: float | None = 0.0
) -> None:
    """Raise ValueError if dispatch violates power, inventory, or boundary constraints."""
    _interval_hours(dispatch.interval_hours)
    _soc_bound(dispatch.initial_soc, battery)
    charge = _vector(dispatch.charge_mw, "Charge")
    discharge = _vector(dispatch.discharge_mw, "Discharge")
    soc = _vector(dispatch.soc_mwh, "State of charge")
    if not charge.shape == discharge.shape == soc.shape:
        raise ValueError("Dispatch arrays must have matching lengths")
    if np.any(np.minimum(charge, discharge) > TOLERANCE):
        raise ValueError("Charge and discharge cannot occur in the same interval")
    powers = np.concatenate((charge, discharge))
    if np.any(powers < -TOLERANCE) or np.any(powers > battery.power_mw + TOLERANCE):
        raise ValueError("Dispatch exceeds battery power limits")
    if np.any(soc < -TOLERANCE) or np.any(soc > battery.energy_mwh + TOLERANCE):
        raise ValueError("State of charge exceeds battery energy limits")
    change = dispatch.interval_hours * (
        battery.efficiency * charge - discharge / battery.efficiency
    )
    actual_change = np.diff(np.r_[dispatch.initial_soc, soc])
    if not np.allclose(actual_change, change, atol=TOLERANCE, rtol=0):
        raise ValueError("State of charge does not match battery energy flows")
    if terminal_soc is not None:
        _soc_bound(terminal_soc, battery)
        if abs(soc[-1] - terminal_soc) > TOLERANCE:
            raise ValueError("Dispatch misses its terminal state of charge")


def optimize(
    prices: ArrayLike,
    battery: Battery = Battery(),
    interval_hours: float = 0.25,
    initial_soc: float = 0.0,
    terminal_soc: float = 0.0,
) -> Dispatch:
    """Maximize price times net MWh less wear, with a fixed terminal inventory."""
    price = _vector(prices, "Prices")
    _interval_hours(interval_hours)
    _soc_bound(initial_soc, battery)
    _soc_bound(terminal_soc, battery)
    circular_cost = (
        price * (1 - battery.round_trip_efficiency)
        + battery.wear_per_mwh * battery.round_trip_efficiency
    )
    if np.any(circular_cost < 0):
        dispatch = _optimize_grid(price, battery, interval_hours, initial_soc, terminal_soc)
        if dispatch is not None:
            validate(dispatch, battery, terminal_soc)
            return dispatch
    return _optimize_linear(price, battery, interval_hours, initial_soc, terminal_soc)


@lru_cache(maxsize=64)
def _grid_transitions(
    battery: Battery, dt: float, initial: float, terminal: float
) -> tuple[FloatArray, FloatArray, FloatArray, NDArray[np.intp], int, int] | None:
    ratio = Fraction(battery.round_trip_efficiency).limit_denominator(32)
    if float(ratio) != battery.round_trip_efficiency:
        return None
    eta = battery.efficiency
    capacity = battery.energy_mwh
    increment = (battery.power_mw * dt / eta) / ratio.denominator
    if not np.isfinite(increment) or increment <= 0 or capacity / increment > 512:
        return None

    # In each fixed direction pattern, an optimal vertex consists of SOC
    # intervals linked by active (zero or full-power) transitions. Each linked
    # component must touch a fixed endpoint or a binding capacity bound.
    # Full-power changes in either direction are integer grid increments.
    anchors = np.array([0.0, capacity, initial, terminal])
    width = int(np.ceil(capacity / increment))
    points = (anchors[:, None] + increment * np.arange(-width, width + 1)).ravel()
    tolerance = 16 * np.finfo(float).eps * max(capacity, increment)
    points = np.sort(
        np.clip(points[(points >= -tolerance) & (points <= capacity + tolerance)], 0, capacity)
    )
    grid = points[np.r_[True, np.diff(points) > tolerance]]
    if grid.size > 512:
        return None
    start, end = (int(np.abs(grid - boundary).argmin()) for boundary in (initial, terminal))
    max_charge = battery.power_mw * dt * eta
    max_discharge = battery.power_mw * dt / eta
    left = np.searchsorted(grid, grid - max_charge - tolerance)
    right = np.searchsorted(grid, grid + max_discharge + tolerance, side="right")
    predecessors = left[:, None] + np.arange(np.max(right - left))
    feasible = predecessors < right[:, None]
    predecessors = np.minimum(predecessors, grid.size - 1)
    delta = grid[:, None] - grid[predecessors]
    discharge_mwh = np.maximum(-delta, 0) * eta
    charge_mwh = np.maximum(delta, 0) / eta
    net_mwh = discharge_mwh - charge_mwh
    costs = np.where(feasible, -battery.wear_per_mwh * discharge_mwh, -np.inf)
    return grid, net_mwh, costs, predecessors, start, end


def _optimize_grid(
    price: FloatArray, battery: Battery, dt: float, initial: float, terminal: float
) -> Dispatch | None:
    transitions = _grid_transitions(battery, dt, initial, terminal)
    if transitions is None:
        return None
    grid, net_mwh, costs, predecessors, start, end = transitions
    values = np.full(grid.size, -np.inf)
    values[start] = 0
    history = np.empty((price.size, grid.size), dtype=np.intp)
    rows = np.arange(grid.size)
    for step, current_price in enumerate(price):
        scores = values[predecessors] + current_price * net_mwh + costs
        best = np.argmax(scores, axis=1)
        values = scores[rows, best]
        history[step] = predecessors[rows, best]
    if not np.isfinite(values[end]):
        return None
    state = end
    soc = np.empty(price.size)
    for step in range(price.size - 1, -1, -1):
        soc[step] = grid[state]
        state = history[step, state]
    change = np.diff(np.r_[initial, soc])
    charge = np.maximum(change, 0) / (dt * battery.efficiency)
    discharge = np.maximum(-change, 0) * battery.efficiency / dt
    return Dispatch(charge, discharge, soc, dt, initial)


def _optimize_linear(
    price: FloatArray,
    battery: Battery,
    interval_hours: float,
    initial_soc: float,
    terminal_soc: float,
) -> Dispatch:
    n = price.size
    eta = battery.efficiency
    power = battery.power_mw

    # Variables are charge MW, discharge MW, and end-of-interval stored MWh.
    unit = eye(n, format="csr")
    soc_difference = diags((-np.ones(n - 1), np.ones(n)), (-1, 0), format="csr")
    balance = hstack((-eta * interval_hours * unit, interval_hours / eta * unit, soc_difference))
    rhs = np.zeros(n)
    rhs[0] = initial_soc
    cost = interval_hours * np.r_[price, battery.wear_per_mwh - price, np.zeros(n)]
    lower = np.zeros(3 * n)
    upper = np.r_[np.full(2 * n, power), np.full(n, battery.energy_mwh)]
    lower[-1] = upper[-1] = terminal_soc

    # Cancelling charge x and discharge eta²*x preserves SOC. It reduces cost by
    # x*dt*[p*(1-eta²)+wear*eta²]. A binary is needed only when this is negative.
    circular_cost = price * (1 - eta**2) + battery.wear_per_mwh * eta**2
    binary_steps = np.flatnonzero(circular_cost < 0)
    if binary_steps.size:
        k = binary_steps.size
        binary_columns = 3 * n + np.arange(k)
        mode_limits = coo_matrix(
            (
                np.r_[np.ones(2 * k), np.full(k, -power), np.full(k, power)],
                (
                    np.tile(np.arange(2 * k), 2),
                    np.r_[binary_steps, n + binary_steps, binary_columns, binary_columns],
                ),
            ),
            shape=(2 * k, 3 * n + k),
        )
        constraints = LinearConstraint(
            vstack((hstack((balance, coo_matrix((n, k)))), mode_limits), format="csc"),
            np.r_[rhs, np.full(2 * k, -np.inf)],
            np.r_[rhs, np.zeros(k), np.full(k, power)],
        )
        result = milp(
            np.r_[cost, np.zeros(k)],
            integrality=np.r_[np.zeros(3 * n), np.ones(k)],
            bounds=Bounds(np.r_[lower, np.zeros(k)], np.r_[upper, np.ones(k)]),
            constraints=constraints,
            options={"mip_rel_gap": 0.0},
        )
    else:
        result = linprog(
            cost,
            A_eq=balance,
            b_eq=rhs,
            bounds=np.column_stack((lower, upper)),
            method="highs",
        )
    if not result.success:
        raise ValueError(f"No optimal battery dispatch found: {result.message}")

    charge = result.x[:n].copy()
    discharge = result.x[n : 2 * n].copy()
    cancellation = np.minimum(charge, discharge / eta**2)
    charge -= cancellation
    discharge -= cancellation * eta**2
    dispatch = Dispatch(charge, discharge, result.x[2 * n : 3 * n], interval_hours, initial_soc)
    validate(dispatch, battery, terminal_soc)
    return dispatch


def ranked_heuristic(hourly_prices: ArrayLike, battery: Battery = Battery()) -> Dispatch:
    """Greedily fill profitable, chronological hourly buy/sell pairs by net spread."""
    prices = _vector(hourly_prices, "Hourly prices")
    charge = np.zeros(prices.size)
    discharge = np.zeros(prices.size)
    soc = np.zeros(prices.size)
    eta = battery.efficiency
    pairs = [
        ((prices[sell] - battery.wear_per_mwh) * eta**2 - prices[buy], buy, sell)
        for buy in range(prices.size)
        for sell in range(buy + 1, prices.size)
    ]
    for spread, buy, sell in sorted(pairs, key=lambda pair: (-pair[0], pair[1], pair[2])):
        if spread <= 0:
            break
        if discharge[buy] > 0 or charge[sell] > 0:
            continue
        stored_mwh = min(
            (battery.power_mw - charge[buy]) * eta,
            (battery.power_mw - discharge[sell]) / eta,
            battery.energy_mwh - np.max(soc[buy:sell]),
        )
        if stored_mwh > TOLERANCE:
            charge[buy] += stored_mwh / eta
            discharge[sell] += stored_mwh * eta
            soc[buy:sell] += stored_mwh
    dispatch = Dispatch(charge, discharge, soc, 1.0)
    validate(dispatch, battery)
    return dispatch


def repeat_hourly(dispatch: Dispatch, repeats: int = 4) -> Dispatch:
    """Expand an hourly dispatch into equal intervals with the same hourly power."""
    if dispatch.interval_hours != 1 or not isinstance(repeats, int) or repeats < 1:
        raise ValueError("Expansion requires hourly dispatch and a positive integer repeat count")
    starts = np.r_[dispatch.initial_soc, dispatch.soc_mwh[:-1]]
    fractions = np.arange(1, repeats + 1) / repeats
    soc = starts[:, None] + (dispatch.soc_mwh - starts)[:, None] * fractions
    return Dispatch(
        np.repeat(dispatch.charge_mw, repeats),
        np.repeat(dispatch.discharge_mw, repeats),
        soc.ravel(),
        1 / repeats,
        dispatch.initial_soc,
    )


def settlement(
    da_price: ArrayLike,
    rt_price: ArrayLike,
    commitment_mw: ArrayLike,
    dispatch: Dispatch,
    battery: Battery = Battery(),
    terminal_soc: float | None = 0.0,
) -> pd.DataFrame:
    """Settle the DA commitment and RT deviations, with wear on actual discharge."""
    validate(dispatch, battery, terminal_soc)
    da = _vector(da_price, "Day-ahead prices")
    rt = _vector(rt_price, "Real-time prices")
    commitment = _vector(commitment_mw, "Day-ahead commitment")
    if not da.shape == rt.shape == commitment.shape == dispatch.net_mw.shape:
        raise ValueError("Prices, commitment, and dispatch must have matching lengths")
    if np.any(np.abs(commitment) > battery.power_mw + TOLERANCE):
        raise ValueError("Day-ahead commitment exceeds battery power limits")
    dt = dispatch.interval_hours
    deviation = dispatch.net_mw - commitment
    da_usd = da * commitment * dt
    rt_usd = rt * deviation * dt
    wear_usd = battery.wear_per_mwh * dispatch.discharge_mw * dt
    return pd.DataFrame(
        {
            "da_price": da,
            "rt_price": rt,
            "commitment_mw": commitment,
            "charge_mw": dispatch.charge_mw,
            "discharge_mw": dispatch.discharge_mw,
            "soc_mwh": dispatch.soc_mwh,
            "net_mw": dispatch.net_mw,
            "deviation_mw": deviation,
            "da_cash": da_usd,
            "rt_cash": rt_usd,
            "wear": wear_usd,
            "net_pnl": da_usd + rt_usd - wear_usd,
        }
    )
