# Backtest method

The experiment asks how much an hourly day-ahead position contributes once a battery can adjust its physical dispatch in real time. It replays settlement prices at ERCOT's North, West and Houston hubs for every operating day in 2024 and 2025. The 2023 archive supplies the initial forecast history. The hub is the settlement proxy for a hypothetical price-taking asset.

## Market clock and data

ERCOT's historical day-ahead (DA) and real-time (RT) settlement point price workbooks supply USD/MWh. The parser reads the reported repeated-hour flag, converts hour-ending labels to UTC interval starts, expands each DA price to the four matching RT quarters, and requires a complete, unique interval grid for each year and hub. The books produce 315,648 aligned rows. The 2024–25 replay uses 210,528 hub-intervals across 731 local operating dates. [DA archive](https://www.ercot.com/mp/data-products/data-product-details?id=NP4-180-ER) · [RT archive](https://www.ercot.com/mp/data-products/data-product-details?id=NP6-785-ER) · [Archive IDs and hashes](archives.json)

| Decision | Inputs | Delivery or replan rule |
| --- | --- | --- |
| DA commitment | Last 56 complete days through delivery day D−2. Median DA price by Central clock hour, matching weekdays to weekdays and weekends to weekends. | Schedule D at 10:00 Central on D−1. Both occurrences of the fall-back hour share the same forecast. |
| RT dispatch | D's cleared DA curve and the last four eligible same-day RT residuals against that curve. The median residual decays with a two-hour half-life. | Replan at each elapsed hour. Use only quarters that ended at least 15 minutes before the decision. Execute the first hour of the new plan. |
| P&L and benchmarks | Realized historical DA and RT settlement prices. | Account for energy in each physical quarter. Use realized prices in the explicitly labeled perfect-information benchmarks. |

The decision tests replace later outcomes with extreme values and check that earlier schedules are unchanged. The annual workbooks carry archive prices. They do not provide the originally posted price vintage or individual posting timestamps. The assumed RT publication delay and the DA historical buffer are timing proxies.

## Storage and settlement

Power is limited to 100 MW and stored energy to 200 MWh. Round-trip efficiency is 90%, divided equally between charging and discharging. The model charges $5 for every MWh discharged. Each day starts and ends empty, and intra-day replans carry forward the actual stored energy. The hourly schedule stays flat within its delivery hour. The physical schedule cannot charge and discharge in the same quarter. With quarterly duration Δ and one-way efficiency η, stored energy changes by Δ × (η × charge MW − discharge MW / η).

Let **q** be signed DA commitment, **p** actual signed dispatch, and **d** discharged MW. Positive means sell into the market. The interval ledger records

```text
DA cash       = Δ × DA price × q
RT cash       = Δ × RT price × (p − q)
wear          = Δ × $5/MWh × d
net P&L       = DA cash + RT cash − wear
              = Δ × [RT price × p + (DA price − RT price) × q − $5/MWh × d]
```

For example, a 100 MW DA sale at $80/MWh with actual output of 40 MW and RT at $120/MWh earns $2,000 in DA cash, pays $1,800 to cover the 60 MW shortfall and incurs $50 in wear. The quarter nets $150. ERCOT specifies hourly DA settlement and 15-minute RT settlement for energy at settlement points. [ERCOT Day-Ahead Market](https://www.ercot.com/mktinfo/dam) · [ERCOT Nodal Protocols, Section 4](https://www.ercot.com/files/docs/2025/02/26/March%201%2C%202025%20Nodal%20Protocols.pdf)

## Strategies and opportunity bounds

| Strategy | Hourly DA position | Physical dispatch |
| --- | --- | --- |
| Ranked DA | Greedily match the most profitable chronological buy/sell pairs on the DA forecast, with capacity, efficiency and wear. | Follow the DA position. |
| Optimized DA | Solve the full day's dispatch on the same DA forecast. | Follow the DA position. |
| RT only | Zero. | Optimize the RT forecast and update hourly. |
| DA + RT | Same DA position as Optimized DA. | Same physical dispatch as RT only. |

For the **DA-only oracle**, optimize the hourly realized DA price. For the **RT-only oracle**, optimize realized quarter-hour RT with the same physical constraints. The **joint oracle** also chooses an hourly DA position with perfect knowledge of the DA minus mean hourly RT spread. The DA position must be feasible as a standalone, hourly, zero-to-zero storage schedule. Once cleared, the model permits any feasible physical schedule and settles deviations at RT. The cash-flow identity separates the optimization into independent DA spread and RT dispatch problems. Physical wear applies once, to RT dispatch.

The solver starts from a linear formulation. Let x be MW of simultaneous charge and η²x be simultaneous discharge. Removing both leaves inventory unchanged and reduces cost by Δx[P(1−η²)+wη²], for price P and discharge wear w. When the bracket is nonnegative the solution can cancel both flows without hurting P&L. A negative bracket requires enforcing a single direction.

At the modeled 90% round-trip efficiency, a dynamic program solves those cases on a finite set of inventory states. With directions fixed, the optimum is achieved at a vertex. Each connected chain of binding transitions starts from a fixed initial, terminal, empty, or full inventory. Its binding transitions change inventory by zero or by a full-power charge or discharge increment. Both increments are multiples of one tenth of the full-power discharge increment, so the grid can include every such vertex without discretizing an otherwise continuous state. For parameters outside the supported grid, SciPy's HiGHS mixed-integer solver enforces direction as a binary choice. [SciPy mixed-integer solver](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html)

## Reading the results

Annual numbers are net of modeled wear and expressed per MW of power. The two-year average equally weights the calendar years. Oracle shares use policy-specific benchmarks, so a policy's share and its total dollars answer different questions. Daily downside and the ex-top-five total show dependence on exceptional dates. The January 13–17, 2024 storm window and December 5–31, 2025 RTC+B window are descriptive. [ERCOT Winter Storm Heather recap](https://www.ercot.com/files/docs/2024/01/31/ERCOT-Monthly-January-2024.pdf) · [ERCOT RTC+B go-live notice](https://www.ercot.com/services/comm/mkt_notices/M-F110525-02)

## Scope

- Hourly DA positions are assumed fully cleared and RT deviations are assumed settled at the realized hub price. A resource's offers, awards, dispatch instructions, nodal basis, ramping and market impact could change the result.
- The fixed empty-inventory boundary ignores overnight inventory value. The model has a linear cycling cost, zero fixed costs, and omits ancillary services, uplift, losses beyond battery efficiency, site constraints, and capital costs.
- The DA position contributes spread P&L when RT is unconstrained by the award. This model cannot estimate the value of bid acceptance, physical obligations tied to awards, or market participation with cross-product constraints.
- Benefits from hourly replanning depend on the simulated information set and timing, and 2024–25 is one historical sample.

GridStatus' public ERCOT archive handlers helped locate the annual workbooks. The implementation reads and validates source data directly. The closest market-design reference found was the open post-RTC+B ERCOT simulator, which includes more detailed offer and acceptance mechanics. [GridStatus](https://github.com/gridstatus/gridstatus) · [Open Simulation Environment for ERCOT](https://github.com/Aurora-Zhang-27/Open-Simulation-Environment-For-ERCOT)
