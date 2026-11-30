-- Cash and P&L in USD for the modeled battery. Show five days per policy and hub.
SELECT hub, strategy, market_date, da_cash, rt_cash, wear, net_pnl
FROM daily_pnl
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY hub, strategy ORDER BY net_pnl, market_date
) <= 5
ORDER BY hub, strategy, net_pnl, market_date;
