-- ============================================================
-- 05_delivery_experience.sql —— 履约与体验：配送时长分箱 vs 评分、超时率
-- 回答：配送慢的订单，是否评分更低、超时更多？
-- 注意：这是相关性分析，不构成因果推断（见数据字典第五节）
-- ============================================================
WITH d AS (
    SELECT
        CASE
            WHEN delivery_days <= 3  THEN '1. 0-3天'
            WHEN delivery_days <= 7  THEN '2. 4-7天'
            WHEN delivery_days <= 14 THEN '3. 8-14天'
            WHEN delivery_days <= 21 THEN '4. 15-21天'
            WHEN delivery_days <= 30 THEN '5. 22-30天'
            ELSE '6. 30天以上'
        END AS days_bucket,
        delivery_days,
        review_score,
        is_late
    FROM order_fact
    WHERE order_status = 'delivered'
      AND delivery_days IS NOT NULL
)
SELECT
    days_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_days,
    ROUND(AVG(review_score), 2) AS avg_score,
    -- is_late 在库里存为 0/1（若从 CSV 直读则为 'True'/'False' 文本，故两种都兼容）
    ROUND(SUM(CASE WHEN is_late IN (1, 'True') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS late_rate_pct
FROM d
GROUP BY days_bucket
ORDER BY days_bucket;
