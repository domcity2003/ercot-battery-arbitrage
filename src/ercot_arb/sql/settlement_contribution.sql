SELECT hub, strategy,
       SUM(da_cash) AS da_cash_usd,
       SUM(rt_cash) AS rt_cash_usd,
       SUM(wear) AS wear_usd,
       SUM(net_pnl) AS net_pnl_usd
FROM daily_pnl
GROUP BY hub, strategy
ORDER BY hub, strategy;
