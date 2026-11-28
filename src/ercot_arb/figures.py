"""Draw the research figures from a saved interval ledger."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.dates import DateFormatter, MonthLocator  # noqa: E402
from matplotlib.ticker import StrMethodFormatter  # noqa: E402

TRADABLE = {
    "ranked_da": ("Ranked DA", "#777f89"),
    "forecast_da": ("Optimized DA", "#28608d"),
    "rt_only": ("RT only", "#00826c"),
    "forecast_da_rt": ("DA + RT", "#bc5025"),
}


def _style(ax) -> None:
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)


def cumulative_pnl(ledger: pd.DataFrame, output: Path) -> None:
    traded = ledger.loc[ledger.strategy.isin(TRADABLE)]
    daily = traded.groupby(["hub", "market_date", "strategy"])["net_pnl"].sum()
    hubs = sorted(traded.hub.unique())
    fig, axes = plt.subplots(
        1, len(hubs), figsize=(11.5, 3.5), sharey=True, squeeze=False, layout="constrained"
    )
    for ax, hub in zip(axes[0], hubs, strict=True):
        total = daily.loc[hub].unstack("strategy").sort_index().cumsum() / 100
        for strategy, (label, color) in TRADABLE.items():
            ax.plot(total.index, total[strategy], color=color, linewidth=1.7, label=label)
        ax.set_title(hub.removeprefix("HB_").title(), loc="left", fontweight="bold")
        ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        ax.xaxis.set_major_locator(MonthLocator(bymonth=[1, 7]))
        ax.xaxis.set_major_formatter(DateFormatter("%b %y"))
        _style(ax)
    axes[0, 0].set_ylabel("Cumulative net P&L per MW")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=4, frameon=False)
    fig.savefig(output, dpi=155)
    plt.close(fig)


def spread_leg(ledger: pd.DataFrame, output: Path) -> pd.DataFrame:
    """Plot the daily P&L of the DA position alone: DA + RT minus RT-only.

    Both strategies share the same physical dispatch and wear, so the difference is
    the hourly DA position settled at the DA minus RT spread.
    """
    rows = ledger.loc[ledger.strategy.isin(["forecast_da_rt", "rt_only"])]
    daily = rows.groupby(["hub", "market_date", "strategy"])["net_pnl"].sum().unstack("strategy")
    leg = (daily.forecast_da_rt - daily.rt_only) / 100
    hubs = sorted(leg.index.get_level_values("hub").unique())
    fig, axes = plt.subplots(
        1, len(hubs), figsize=(11.5, 3.4), sharey=True, squeeze=False, layout="constrained"
    )
    for ax, hub in zip(axes[0], hubs, strict=True):
        values = np.sort(leg.loc[hub].to_numpy())
        rank = np.arange(1, len(values) + 1) / len(values) * 100
        colors = np.where(values >= 0, "#00826c", "#bc5025")
        ax.bar(rank, values, width=100 / len(values), color=colors, linewidth=0)
        ax.axhline(0, color="#b9b9b9", linewidth=0.8)
        ax.set_title(hub.removeprefix("HB_").title(), loc="left", fontweight="bold")
        ax.set_xlabel("Days, sorted from worst to best (%)")
        ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        ax.annotate(
            f"worst {values[0]:,.0f}\nmedian {np.median(values):+,.0f}\nbest {values[-1]:+,.0f}",
            xy=(0.04, 0.95),
            xycoords="axes fraction",
            va="top",
            fontsize=8,
        )
        _style(ax)
    axes[0, 0].set_ylabel("DA position P&L per MW-day")
    fig.savefig(output, dpi=155)
    plt.close(fig)
    return leg.rename("da_leg_pnl_per_mw").reset_index()


def recourse_cases(
    ledger: pd.DataFrame,
    hub: str,
    output: Path,
) -> tuple[pd.Timestamp, pd.Timestamp]:
    rows = ledger.loc[ledger.hub.eq(hub) & ledger.strategy.isin(["forecast_da", "forecast_da_rt"])]
    net = rows.groupby(["market_date", "strategy"])["net_pnl"].sum().unstack("strategy")
    difference = net.forecast_da_rt - net.forecast_da
    cases = (difference.idxmax(), difference.idxmin())
    fig, axes = plt.subplots(3, 2, figsize=(11.5, 7.2), layout="constrained", sharex="col")
    for column, day in enumerate(cases):
        pair = rows.loc[rows.market_date.eq(day)]
        combined = pair.loc[pair.strategy.eq("forecast_da_rt")].sort_values("timestamp_utc")
        fixed = pair.loc[pair.strategy.eq("forecast_da")].sort_values("timestamp_utc")
        elapsed = np.arange(len(combined)) / 4
        prices, storage, cash = axes[:, column]
        for field, label, color in (
            ("rt_price", "Realized RT", "#242e3e"),
            ("rt_forecast", "Forecast RT", "#00826c"),
            ("da_price", "Cleared DA", "#28608d"),
        ):
            prices.step(elapsed, combined[field], where="post", color=color, label=label)
        for strategy, track in (("forecast_da", fixed), ("forecast_da_rt", combined)):
            label, color = TRADABLE[strategy]
            storage.plot(elapsed + 0.25, track.soc_mwh, color=color, label=label)
        incremental = combined.net_pnl.to_numpy() - fixed.net_pnl.to_numpy()
        cash.plot(elapsed + 0.25, incremental.cumsum(), color="#bc5025", linewidth=1.7)
        cash.axhline(0, color="#b9b9b9", linewidth=0.8)
        cash.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        prices.set_title(
            f"{day:%b %d, %Y}  |  {difference.loc[day]:+,.0f} USD",
            loc="left",
            fontweight="bold",
        )
        for ax in axes[:, column]:
            _style(ax)
        cash.set_xticks(np.arange(0, len(combined) / 4 + 1, 4))
        cash.set_xlabel("Hours since Central midnight")
    axes[0, 0].set_ylabel("Price ($/MWh)")
    axes[1, 0].set_ylabel("Stored energy (MWh)")
    axes[2, 0].set_ylabel("Cumulative difference in P&L")
    axes[0, 0].legend(loc="upper left", fontsize=8, frameon=False)
    axes[1, 0].legend(loc="upper left", fontsize=8, frameon=False)
    fig.savefig(output, dpi=155)
    plt.close(fig)
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("outputs/ledger.csv.gz"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--hub", default="HB_WEST")
    args = parser.parse_args()
    ledger = pd.read_csv(args.ledger, parse_dates=["market_date", "timestamp_utc"])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    cumulative_pnl(ledger, args.output_dir / "cumulative-pnl.png")
    spread_leg(ledger, args.output_dir / "da-leg-days.png")
    best, worst = recourse_cases(ledger, args.hub, args.output_dir / "recourse-days.png")
    print(f"{args.hub} largest gain and loss from recourse: {best:%Y-%m-%d}, {worst:%Y-%m-%d}")


if __name__ == "__main__":
    main()
