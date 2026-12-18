-- ============================================================
-- 08_delivery_by_category.sql —— 履约归因②：哪些品类天然慢
-- 目的：判断慢件是"物流问题"还是"品类属性问题"（大件家具/床品本就慢）
-- 只看订单量 ≥ 300 的品类，避免小样本噪声
-- ============================================================
SELECT
    main_category,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_days,
    ROUND(SUM(CASE WHEN delivery_days > 21 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS slow_rate_pct,
    ROUND(AVG(review_score), 2) AS avg_score,
    ROUND(AVG(gmv), 2) AS avg_gmv,
    ROUND(AVG(freight_amount), 2) AS avg_freight
FROM order_fact
WHERE order_status = 'delivered'
  AND delivery_days IS NOT NULL
  AND main_category IS NOT NULL
GROUP BY main_category
HAVING COUNT(*) >= 300
ORDER BY slow_rate_pct DESC;
