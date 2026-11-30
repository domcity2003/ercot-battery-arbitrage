import csv
from datetime import UTC, date, datetime, timedelta

import duckdb
import pytest

from ercot_arb.risk import load_ledger, query


def test_daily_risk_and_desk_queries_use_the_same_interval_cash(tmp_path):
    fields = ("timestamp_utc", "market_date", "hub", "strategy", "da_cash", "rt_cash",
              "wear", "net_pnl")
    ledger = tmp_path / "ledger.csv"
    with ledger.open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(fields)
        for i in range(21):
            day = date(2024, 1, 25) + timedelta(days=i)
            for hour in (6, 7):
                ts = datetime(day.year, day.month, day.day, hour, tzinfo=UTC)
                pnl = -100 if i == 0 else i
                writer.writerow([ts, day, "HB_WEST", "rt_only", 0, pnl + 2, 2, pnl])

    with duckdb.connect() as db:
        assert load_ledger(db, ledger) == 42
        hub, policy, days, p05, median, p95, var, es = query(db, "daily_risk", [2]).fetchone()
        assert (hub, policy, days) == ("HB_WEST", "rt_only", 21)
        assert (p05, median, p95, var) == pytest.approx((1, 10, 19, -1))
        assert es == pytest.approx(-(-100 + 0.05) / 1.05)

        total = query(db, "settlement_contribution").fetchone()
        da, rt, wear, pnl = total[2:]
        assert da + rt - wear == pnl
        assert sum(row[-1] for row in query(db, "monthly_pnl").fetchall()) == pnl
        assert query(db, "worst_days").fetchone()[-1] == -200

        # A broken replacement must leave the previously built ledger and view intact.
        lines = ledger.read_text().splitlines()
        ledger.write_text("\n".join([*lines, lines[1]]) + "\n")
        with pytest.raises(ValueError, match="Duplicate ledger interval"):
            load_ledger(db, ledger)
        assert query(db, "settlement_contribution").fetchone() == total
