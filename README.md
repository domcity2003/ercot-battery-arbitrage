# ERCOT battery arbitrage

**A 100 MW / 200 MWh battery trading ERCOT hub prices made $41,000–$49,000 per MW-year in a 2024–25 backtest, about 39% of what perfect foresight would have earned.** The best policy replans every hour in real time and also holds a day-ahead position. That day-ahead position behaves like selling insurance: it earns a little on most days and loses a lot on a few.

The backtest uses public ERCOT settlement prices for the Houston, North and West hubs on all 731 days of 2024–25. It counts 90% round-trip efficiency, $5/MWh cycling wear, and the cost of buying back day-ahead sales in real time. Every forecast uses only data available at decision time, and tests check that changing future prices never changes an earlier decision.

**What the day-ahead position adds.** Real-time-only and day-ahead + real-time move the battery identically, so their difference is the day-ahead position alone. It added $3,856–$4,283 per MW-year and made money on 63–64% of days, about +$16 per MW on a typical day. Its five worst days lost more ($9,000–$10,100 per MW) than its five best days made ($7,300–$7,800). Without the five best days the edge nearly disappears ($9–$626 per MW-year). Without the five worst days it doubles ($8,800–$9,000). The worst day at every hub was August 20, 2024, when real-time prices spiked in the evening above the price the battery had sold at day-ahead. At West, the combined policy lost $190,564 on January 15, 2025 after emptying the battery before a morning spike it had sold day-ahead.

![Daily P&L of the day-ahead position, sorted from worst to best day](docs/da-leg-days.png)

| Net energy P&L per MW-year | Houston | North | West |
| --- | ---: | ---: | ---: |
| Ranked day-ahead | $35,877 | $38,294 | $42,784 |
| Optimized day-ahead | $36,249 | $38,968 | $42,978 |
| Real-time only | $36,925 | $39,952 | $44,900 |
| Day-ahead + real-time | **$41,208** | **$43,809** | **$49,075** |

![Cumulative net energy P&L for the four policies across Houston, North and West in 2024–25](docs/cumulative-pnl.png)

The combined policy captured 38–39% of its perfect-information benchmark. The replay assumes full day-ahead awards, price-taking real-time settlement, and a publication delay for archive prices. The [research note](docs/research.md) follows two trades and reports how the result changes with a longer delay. The [method](docs/method.md) specifies the decision clocks, constraints and settlement equations.

## Trace the day-ahead downside in Power BI

Clone the repo or download and extract its ZIP. Open [the Power BI project](power-bi/ERCOT%20Tail%20Replay.pbip) in free Power BI Desktop on Windows and select **Refresh now** to load the embedded snapshot. **Daily P&L** covers all 731 delivery dates for four policies at three hubs. Set **Has interval trace** to **Yes** to find the five best and five worst days for the incremental day-ahead position at each hub.

On **Quarter-hour settlement**, start with **West**, **2024-08-20**, and **Day-ahead + real-time**. Compare the two settlement prices, scheduled and actual MW, stored energy, and cash flows. Switch to **Real-time only**. The modeled battery earned **$105,800.88** with the day-ahead position and **$467,946.51** without it, a **$362,145.63** difference with the same physical dispatch. Daily results use USD per MW of capacity. Interval cash uses USD for the modeled 100 MW battery.

[See the Power BI interval settlement page](power-bi/previews/Quarter-hour%20settlement.png). After reproducing the historical ledger and report below, run `uv run --locked python -m ercot_arb.power_bi` to rebuild the embedded snapshot. The exporter checks the selected interval cash against the daily results before writing the Power BI model.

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
