# ERCOT battery arbitrage

How much does committing energy day-ahead add once a battery can replan in real time? This backtest compares four dispatch policies for a 100 MW / 200 MWh battery at three ERCOT hubs across 2024–25. It accounts for efficiency, cycling wear, and real-time deviations from hourly day-ahead positions.

**The day-ahead position added $3,856–$4,283 per MW-year to the same real-time dispatch.** Excluding the five largest daily gains at each hub reduced that advantage to $9–$626 per MW-year. At West, the combined policy also lost $190,564 on a single day when it ran out of energy before a price spike and had to buy back its day-ahead commitment.

| Net energy P&L per MW-year | Houston | North | West |
| --- | ---: | ---: | ---: |
| Ranked day-ahead | $35,877 | $38,294 | $42,784 |
| Optimized day-ahead | $36,249 | $38,968 | $42,978 |
| Real-time only | $36,925 | $39,952 | $44,900 |
| Day-ahead + real-time | **$41,208** | **$43,809** | **$49,075** |

![Cumulative net energy P&L for the four policies across Houston, North and West in 2024–25](docs/cumulative-pnl.png)

The combined policy captured 38–39% of its perfect-information benchmark. The replay assumes full day-ahead awards, price-taking real-time settlement, and a publication delay for archive prices. The [research note](docs/research.md) follows two trades and reports how the result changes with a longer delay. The [method](docs/method.md) specifies the decision clocks, constraints and settlement equations.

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
