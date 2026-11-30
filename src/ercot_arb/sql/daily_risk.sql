-- Exclude perfect-foresight benchmarks. Cash is normalized by rated power capacity.
WITH daily AS (
    SELECT hub, strategy, market_date, net_pnl / ? AS pnl_per_mw
    FROM daily_pnl
    WHERE strategy IN ('ranked_da', 'forecast_da', 'rt_only', 'forecast_da_rt')
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY hub, strategy ORDER BY pnl_per_mw, market_date)
               AS loss_rank,
           COUNT(*) OVER (PARTITION BY hub, strategy) * 0.05 AS tail_days
    FROM daily
)
SELECT hub, strategy, COUNT(*) AS days,
       QUANTILE_CONT(pnl_per_mw, 0.05) AS p05,
       QUANTILE_CONT(pnl_per_mw, 0.50) AS p50,
       QUANTILE_CONT(pnl_per_mw, 0.95) AS p95,
       -p05 AS var_95,
       -SUM(pnl_per_mw * GREATEST(0, LEAST(1, tail_days + 1 - loss_rank)))
           / MAX(tail_days) AS es_95
FROM ranked
GROUP BY hub, strategy
ORDER BY hub, strategy;
