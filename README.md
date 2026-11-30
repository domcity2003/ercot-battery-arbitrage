# ERCOT battery arbitrage

**A 100 MW / 200 MWh battery trading ERCOT hub prices made $41,000–$49,000 per MW-year in a 2024–25 backtest, about 39% of what perfect foresight would have earned.** The best policy replans every hour in real time and also holds a day-ahead position. That day-ahead position behaves like selling insurance: it earns a little on most days and loses a lot on a few.

[Power BI replay](#trace-the-day-ahead-downside-in-power-bi) · [Daily risk](#daily-pl-risk) · [Reproduce the backtest](#run-it)

![Cumulative net energy P&L for the four policies across Houston, North and West in 2024–25.](docs/cumulative-pnl.png)

## Backtest results

The backtest uses public ERCOT settlement prices for the Houston, North and West hubs on all 731 days of 2024–25. It counts 90% round-trip efficiency, $5/MWh cycling wear, and the cost of buying back day-ahead sales in real time. Every forecast uses only data available at decision time, and tests check that changing future prices never changes an earlier decision.

**What the day-ahead position adds.** Real-time-only and day-ahead + real-time move the battery identically, so their difference is the day-ahead position alone. It added $3,856–$4,283 per MW-year and made money on 63–64% of days, about +$16 per MW on a typical day. Its five worst days lost more ($9,000–$10,100 per MW) than its five best days made ($7,300–$7,800). Without the five best days the edge nearly disappears ($9–$626 per MW-year). Without the five worst days it doubles ($8,800–$9,000). The worst day at every hub was August 20, 2024, when real-time prices spiked in the evening above the price the battery had sold at day-ahead. At West, the combined policy lost $190,564 on January 15, 2025 after emptying the battery before a morning spike it had sold day-ahead.

![Daily P&L of the day-ahead position, sorted from worst to best day](docs/da-leg-days.png)

| Net energy P&L per MW-year | Houston | North | West |
| --- | ---: | ---: | ---: |
| Ranked day-ahead | $35,877 | $38,294 | $42,784 |
| Optimized day-ahead | $36,249 | $38,968 | $42,978 |
| Real-time only | $36,925 | $39,952 | $44,900 |
| Day-ahead + real-time | **$41,208** | **$43,809** | **$49,075** |

The combined policy captured 38–39% of its perfect-information benchmark. The replay assumes full day-ahead awards, price-taking real-time settlement, and a publication delay for archive prices. The [research note](docs/research.md) follows two trades and reports how the result changes with a longer delay. The [method](docs/method.md) specifies the decision clocks, constraints and settlement equations.

## Trace the day-ahead downside in Power BI

![Power BI interval settlement for West on August 20, 2024, showing the real-time price spike above day-ahead prices and the quarter-hour cash flows below.](power-bi/previews/Quarter-hour%20settlement.png)

*The quarter-hour view shows where the real-time spike hit the day-ahead position.*

<details>
<summary>See the daily P&L page</summary>

![Power BI daily P&L page with hub and policy filters and a table of delivery days.](power-bi/previews/Daily%20P%26L.png)

</details>

Clone the repo or download and extract its ZIP. Open [the Power BI project](power-bi/ERCOT%20Tail%20Replay.pbip) in free Power BI Desktop on Windows and select **Refresh now** to load the embedded snapshot. **Daily P&L** covers all 731 delivery dates for four policies at three hubs. Set **Has interval trace** to **Yes** to find the five best and five worst days for the incremental day-ahead position at each hub.

On **Quarter-hour settlement**, start with **West**, **2024-08-20**, and **Day-ahead + real-time**. Compare the two settlement prices, scheduled and actual MW, stored energy, and cash flows. Switch to **Real-time only**. The modeled battery earned **$105,800.88** with the day-ahead position and **$467,946.51** without it, a **$362,145.63** difference with the same physical dispatch. Daily results use USD per MW of capacity. Interval cash uses USD for the modeled 100 MW battery.

After reproducing the historical ledger and report below, run `uv run --locked python -m ercot_arb.power_bi` to rebuild the embedded snapshot. The exporter checks the selected interval cash against the daily results before writing the Power BI model.

## Daily P&L risk

At West, the combined policy still earned **$22.90/MW** at the 5th percentile, but averaged a **$91.84/MW loss** over its worst 5% of days. Real-time only lost **$10.21/MW** on average in its own worst 5%, with a lower median daily P&L.

The historical distributions use all 731 local delivery days for each policy and hub. P&L includes both settlements and cycling wear. Figures are USD per MW of battery power capacity. VaR is the negative of the interpolated 5th-percentile P&L. Expected shortfall is the negative mean of the worst 5%, using a fractional weight for the boundary day. Negative VaR or expected shortfall means the corresponding result is a gain. These estimates describe the 2024–25 backtest sample.

| Hub | Policy | P05 | Median | P95 | 95% VaR | 95% expected shortfall |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Houston | Optimized day-ahead | $8.47 | $54.86 | $246.24 | -$8.47 | $2.03 |
| Houston | Day-ahead + real-time | $9.41 | $66.23 | $291.62 | -$9.41 | $53.93 |
| Houston | Ranked day-ahead | $7.85 | $53.97 | $241.47 | -$7.85 | $3.89 |
| Houston | Real-time only | -$0.56 | $51.23 | $239.40 | $0.56 | $11.20 |
| North | Optimized day-ahead | $9.68 | $59.01 | $276.39 | -$9.68 | $0.34 |
| North | Day-ahead + real-time | $12.81 | $71.16 | $305.17 | -$12.81 | $54.69 |
| North | Ranked day-ahead | $5.85 | $58.21 | $277.90 | -$5.85 | $4.19 |
| North | Real-time only | -$1.05 | $53.98 | $264.09 | $1.05 | $13.31 |
| West | Optimized day-ahead | $14.28 | $69.57 | $309.53 | -$14.28 | -$2.47 |
| West | Day-ahead + real-time | $22.90 | $84.84 | $335.47 | -$22.90 | $91.84 |
| West | Ranked day-ahead | $13.76 | $69.33 | $309.53 | -$13.76 | -$1.22 |
| West | Real-time only | -$0.02 | $71.10 | $323.45 | $0.02 | $10.21 |

![Daily P&L histograms for four trading policies across Houston, North and West, with a logarithmic day count and the fifth percentile marked](docs/daily-pnl-distributions.png)

After generating the replay ledger, run the following command to build the DuckDB database and reproduce the table and histograms.

```console
uv run --locked --group research python -m ercot_arb.risk
```

The database is `outputs/settlement.duckdb`. Its `interval_ledger` table keeps the full interval replay, including the perfect-foresight benchmarks. The `daily_pnl` view rolls up cash by hub, policy and local delivery date. CSV and Markdown outputs go in `outputs/risk/`. The desk queries use USD for the entire modeled battery.

- [Worst delivery days by policy and hub](src/ercot_arb/sql/worst_days.sql)
- [Monthly net P&L](src/ercot_arb/sql/monthly_pnl.sql)
- [Day-ahead cash, real-time cash and wear](src/ercot_arb/sql/settlement_contribution.sql)
- [Daily VaR and expected shortfall](src/ercot_arb/sql/daily_risk.sql)

The input is the same replay of [public ERCOT settlement prices](docs/method.md) used for the annual results. ERCOT's terms allow public market data in compilations, charts and analyses. [ERCOT Terms of Use, section 5](https://www.ercot.com/help/terms).

## Run it

With [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, the synthetic day runs offline after dependency setup. It uses the same dispatch and accounting code as the historical experiment. Expect 100 quarter-hours and seven strategy and benchmark rows for the 25-hour fall-back day.

```console
uv sync --locked
uv run --locked python -m ercot_arb.demo
uv run --locked pytest -q
```

To reproduce the historical run, fetch the six ERCOT public workbooks, replay the strategies, and generate the report and figures. The download is about 48 MB. Parsing the workbooks and running the three-hub replay can each take several minutes. Raw prices and the interval ledger stay local.

```console
uv sync --locked --group research
uv run --locked --group research python -m ercot_arb.data
uv run --locked --group research python -m ercot_arb.replay
uv run --locked --group research python -m ercot_arb.audit
uv run --locked --group research python -m ercot_arb.report
uv run --locked --group research python -m ercot_arb.figures
```

`outputs/ledger.csv.gz` holds interval prices, scheduled and actual MW, stored energy, and DA cash, RT cash, wear and net P&L. `outputs/results.md` and its daily CSV contain the summaries. [Method, assumptions and source provenance](docs/method.md)
