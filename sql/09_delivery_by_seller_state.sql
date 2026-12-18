-- ============================================================
-- 09_delivery_by_seller_state.sql —— 履约归因③：发货州时效差异
-- 目的：定位是哪些发货地的履约能力拖后腿（用于运营考核）
-- 只看订单量 ≥ 500 的州，避免小样本
-- ============================================================
WITH seller_amt AS (
    SELECT order_id, seller_state, SUM(price) AS amt
    FROM order_items
    WHERE seller_state IS NOT NULL
    GROUP BY order_id, seller_state
),
main_seller AS (
    SELECT order_id, seller_state
    FROM (
        SELECT order_id, seller_state,
               ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY amt DESC) AS rn
        FROM seller_amt
    )
    WHERE rn = 1
)
SELECT
    m.seller_state,
    COUNT(*) AS orders,
    ROUND(AVG(f.delivery_days), 1) AS avg_days,
    ROUND(SUM(CASE WHEN f.delivery_days > 21 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS slow_rate_pct,
    ROUND(SUM(CASE WHEN f.is_late IN (1, 'True') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS late_rate_pct,
    ROUND(AVG(f.review_score), 2) AS avg_score
FROM order_fact f
JOIN main_seller m ON f.order_id = m.order_id
WHERE f.order_status = 'delivered'
  AND f.delivery_days IS NOT NULL
GROUP BY m.seller_state
HAVING COUNT(*) >= 500
ORDER BY slow_rate_pct DESC;
