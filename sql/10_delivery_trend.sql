-- ============================================================
-- 10_delivery_trend.sql —— 履约归因④：时效是否在改善
-- 目的：慢件率是持续问题还是阶段性恶化？决定建议是"治理"还是"监控"
-- ============================================================
SELECT
    purchase_month,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_days,
    ROUND(SUM(CASE WHEN delivery_days > 21 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS slow_rate_pct,
    ROUND(SUM(CASE WHEN is_late IN (1, 'True') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS late_rate_pct,
    ROUND(AVG(review_score), 2) AS avg_score
FROM order_fact
WHERE order_status = 'delivered'
  AND delivery_days IS NOT NULL
GROUP BY purchase_month
ORDER BY purchase_month;
