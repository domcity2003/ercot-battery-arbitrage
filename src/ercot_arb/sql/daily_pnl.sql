CREATE OR REPLACE VIEW daily_pnl AS
SELECT hub, strategy, market_date,
       SUM(da_cash) AS da_cash,
       SUM(rt_cash) AS rt_cash,
       SUM(wear) AS wear,
       SUM(net_pnl) AS net_pnl
FROM interval_ledger
GROUP BY hub, strategy, market_date;
