-- ============================================================
-- 06_customer_repeat.sql —— 客户结构：订单频次分布、复购率、GMV 贡献
-- 口径：按 customer_unique_id（真实客户）聚合，不是 customer_id
-- 回答：这是一门靠拉新还是靠复购的生意？
-- ============================================================
WITH cust AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS order_cnt,
        SUM(gmv)                 AS gmv
    FROM order_fact
    WHERE order_status = 'delivered'
      AND gmv IS NOT NULL
    GROUP BY customer_unique_id
),
bucket AS (
    SELECT
        CASE
            WHEN order_cnt = 1  THEN '1. 仅1单'
            WHEN order_cnt = 2  THEN '2. 2单'
            WHEN order_cnt <= 4 THEN '3. 3-4单'
            ELSE '4. 5单及以上'
        END AS order_bucket,
        COUNT(*)  AS customers,
        SUM(gmv)  AS gmv,
        MIN(order_cnt) AS min_cnt
    FROM cust
    GROUP BY 1
)
SELECT
    order_bucket,
    customers,
    ROUND(customers * 100.0 / SUM(customers) OVER (), 2) AS customer_share_pct,
    ROUND(gmv, 2) AS gmv,
    ROUND(gmv * 100.0 / SUM(gmv) OVER (), 2) AS gmv_share_pct
FROM bucket
ORDER BY min_cnt;
