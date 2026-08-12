-- kpi_queries.sql
-- ----------------
-- KPI queries for the digital payments dataset. Run these against
-- payments.db (built by load_to_sqlite.py) which has two tables:
--   fact_transactions  (one row per transaction)
--   dim_users          (one row per user, with home_city, city_tier)
--
-- These mirror the kind of KPIs a payments analyst tracks daily:
-- success rate, transaction volume, category mix, and geographic
-- trends.

-- ===========================================================
-- 1. daily_kpis
-- Overall trend: transaction count, value, and success rate per day.
-- ===========================================================
-- name: daily_kpis
SELECT
    date,
    COUNT(*)                                                   AS total_transactions,
    ROUND(SUM(amount), 2)                                      AS total_value,
    SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)        AS successful_transactions,
    ROUND(100.0 * SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct
FROM fact_transactions
GROUP BY date
ORDER BY date;


-- ===========================================================
-- 2. category_performance
-- Which merchant categories drive the most volume and value,
-- and where failure rates are highest.
-- ===========================================================
-- name: category_performance
SELECT
    merchant_category,
    COUNT(*)                                                   AS total_transactions,
    ROUND(SUM(amount), 2)                                      AS total_value,
    ROUND(AVG(amount), 2)                                      AS avg_transaction_value,
    ROUND(100.0 * SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM fact_transactions
GROUP BY merchant_category
ORDER BY total_value DESC;


-- ===========================================================
-- 3. city_performance
-- Geographic breakdown: joins to dim_users to bring in city_tier,
-- showing how transaction success rate differs by city tier
-- (useful for spotting infra/network issues in smaller cities).
-- ===========================================================
-- name: city_performance
SELECT
    t.city,
    u.city_tier,
    COUNT(*)                                                   AS total_transactions,
    ROUND(SUM(t.amount), 2)                                    AS total_value,
    ROUND(100.0 * SUM(CASE WHEN t.status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct
FROM fact_transactions t
JOIN dim_users u ON t.user_id = u.user_id
GROUP BY t.city, u.city_tier
ORDER BY total_value DESC;


-- ===========================================================
-- 4. payment_method_mix
-- Share of transactions and failure rate by payment method
-- (UPI vs Wallet vs Cards vs Net Banking).
-- ===========================================================
-- name: payment_method_mix
SELECT
    payment_method,
    COUNT(*)                                                   AS total_transactions,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_transactions), 2) AS pct_of_total,
    ROUND(100.0 * SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM fact_transactions
GROUP BY payment_method
ORDER BY total_transactions DESC;


-- ===========================================================
-- 5. hourly_pattern
-- What time of day do transactions peak? Useful for capacity
-- planning and identifying peak-load windows.
-- ===========================================================
-- name: hourly_pattern
SELECT
    hour,
    COUNT(*)                                                   AS total_transactions,
    ROUND(AVG(amount), 2)                                      AS avg_transaction_value
FROM fact_transactions
GROUP BY hour
ORDER BY hour;
