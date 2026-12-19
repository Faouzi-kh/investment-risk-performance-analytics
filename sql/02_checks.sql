USE InvestmentRiskDB;
GO

-- Portfolio target weights must sum to 100%.
SELECT portfolio_name, SUM(target_weight) AS total_weight
FROM analytics.portfolio_weights
GROUP BY portfolio_name
HAVING ABS(SUM(target_weight) - 1.0) >= 0.000001;

-- Expected demonstration counts.
SELECT 'dim_instrument' AS table_name, COUNT_BIG(*) AS row_count FROM analytics.dim_instrument
UNION ALL SELECT 'dim_portfolio', COUNT_BIG(*) FROM analytics.dim_portfolio
UNION ALL SELECT 'daily_performance', COUNT_BIG(*) FROM analytics.daily_performance
UNION ALL SELECT 'portfolio_metrics', COUNT_BIG(*) FROM analytics.portfolio_metrics
UNION ALL SELECT 'benchmark_metrics', COUNT_BIG(*) FROM analytics.benchmark_metrics;

-- No duplicate daily entity observations should exist; the primary key also
-- enforces this, but the check is useful after a bulk load into staging.
SELECT performance_date, entity_name, COUNT_BIG(*) AS duplicates
FROM analytics.daily_performance
GROUP BY performance_date, entity_name
HAVING COUNT_BIG(*) > 1;
GO
