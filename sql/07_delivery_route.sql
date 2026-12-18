-- ============================================================
-- 07_delivery_route.sql —— 履约归因①：同州件 vs 跨州件
-- 目的：验证"配送慢"是否主要由跨州长途运输造成
-- 做法：用窗口函数取每单金额最高的卖家作为"发货方"，判断买卖双方是否同州
-- 慢件口径：delivery_days > 21（图5 显示 21 天后评分与超时率明显恶化）
-- ============================================================
WITH seller_amt AS (
    SELECT
        order_id,
        seller_state,
        SUM(price) AS amt
    FROM order_items
    WHERE seller_state IS NOT NULL
    GROUP BY order_id, seller_state
),
main_seller AS (
    SELECT order_id, seller_state
    FROM (
        SELECT
            order_id,
            seller_state,
            ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY amt DESC) AS rn
        FROM seller_amt
    )
    WHERE rn = 1
),
base AS (
    SELECT
        CASE WHEN f.customer_state = m.seller_state THEN '同州' ELSE '跨州' END AS route,
        f.delivery_days,
        f.review_score,
        f.is_late,
        f.freight_amount
    FROM order_fact f
    JOIN main_seller m ON f.order_id = m.order_id
    WHERE f.order_status = 'delivered'
      AND f.delivery_days IS NOT NULL
)
SELECT
    route,
    COUNT(*) AS orders,
    ROUND(AVG(delivery_days), 1) AS avg_days,
    ROUND(SUM(CASE WHEN delivery_days > 21 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS slow_rate_pct,
    ROUND(SUM(CASE WHEN is_late IN (1, 'True') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS late_rate_pct,
    ROUND(AVG(review_score), 2) AS avg_score,
    ROUND(AVG(freight_amount), 2) AS avg_freight
FROM base
GROUP BY route
ORDER BY avg_days DESC;
