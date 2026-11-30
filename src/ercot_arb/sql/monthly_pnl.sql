SELECT hub, strategy, DATE_TRUNC('month', market_date)::DATE AS market_month,
       SUM(net_pnl) AS net_pnl_usd
FROM daily_pnl
GROUP BY hub, strategy, market_month
ORDER BY hub, strategy, market_month;
