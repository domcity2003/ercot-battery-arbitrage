# What did committing day-ahead add?

November 28, 2026 · Codex with GPT-6.2 Sol and GPT-6.1 Terra

Across 2024–25, the combined strategy earned more than real-time-only in every hub-year. Both used the same physical dispatch and paid the same cycling wear. The difference therefore measures the modeled hourly day-ahead position, settled at the spread between the DA and RT prices. The calendar-based DA forecast predicts outright DA prices. It makes no direct prediction of that spread.

| DA + RT minus RT only, $/MW-year | Houston | North | West |
| --- | ---: | ---: | ---: |
| All days | $4,283 | $3,856 | $4,175 |
| Excluding five largest gains in each hub | $626 | $9 | $264 |

The spread position added value on 63–64% of delivery days. A few large favorable spreads accounted for most of its net contribution over the two years. The comparison excludes the five largest *paired differences*, so both strategies lose the same dates at each hub. The report divides the remaining cash by the original two years of installed capacity.

## Buying back the West commitment

The chart selects the largest gain and largest loss from adding RT replanning to the same day-ahead schedule at West. All times are Central and all cash values in the case study are for the full 100 MW battery.

![West prices, state of charge and incremental P&L for the best and worst days of adding real-time replanning](recourse-days.png)

- **November 17, 2024.** The rolling policy sold 100 MW at 15:00 when the RT price reached $3,904.26/MWh. It had 200 MWh at the start of that quarter and held no day-ahead position for the hour. That quarter contributed $97,482 after wear, and replanning added $257,396 over the full day versus the fixed DA schedule. The RT-only strategy earned another $6,704 because it had no DA spread exposure.
- **January 15, 2025.** The rolling policy emptied its battery before the morning price spike. It delivered zero against an 89.74 MW DA sale during the 07:00 hour, when quarter-hour RT prices ranged from $1,409 to $2,259/MWh. It booked $10,445 in DA proceeds for the day but paid $199,611 net in RT deviations and $1,399 in wear, for a $190,564 net loss. The fixed DA schedule had inventory for those commitments and earned $8,548.

The four-policy ranking on these dates depends on both inventory and the spread position. In the loss case, RT-only made $8,129 with the same physical dispatch as the combined strategy. The oversized loss came from the financial commitment while the battery was empty.

## Two more market checks

During Winter Storm Heather, January 13–17, 2024, the fixed optimized DA policy earned more than DA + RT at each hub. At West the totals were $5,321 and $4,905 per MW over the event, respectively. All three hubs saw their sample summer RT maximum on August 20, 2024 at 19:30. RT-only earned about $4,680 per MW at West that day and the combined policy earned $1,058 per MW. The DA leg cost roughly $362,000 on the 100 MW West battery that day, the largest modeled DA spread loss at that hub. [ERCOT storm recap](https://www.ercot.com/files/docs/2024/01/31/ERCOT-Monthly-January-2024.pdf)

Extending the assumed RT publication delay from 15 to 60 minutes reduced annualized net P&L for both rolling policies by $582–$912 per MW across the three hubs. The combined policy still led at each hub over the two-year average. The DA commitment and its incremental spread P&L are identical in both runs. To reproduce the sensitivity, add `--lag-steps 5 --output outputs/ledger-lag60.csv.gz` to the replay command and pass that path to the report with `--ledger`.

The combined policy captured 38–39% of its joint perfect-information benchmark. The fixed DA optimizer captured 85–87% of its DA-only benchmark and improved on the same-forecast ranked rule by $194–$674 per MW-year. The smaller optimization gain points to the value of the information and decisions that actually change the timing of dispatch. The benchmark gives the joint oracle advance knowledge of both the RT price and the DA–RT spread. [Full results](results.md) · [Model and limitations](method.md)
