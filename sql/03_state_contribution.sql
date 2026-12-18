-- ============================================================
-- 03_state_contribution.sql —— 地区结构：各州 GMV、占比与集中度
-- 回答：销售是否过度依赖少数州？CR5 是多少？
-- ============================================================
WITH st AS (
    SELECT
        customer_state AS state,
        SUM(gmv)                 AS gmv,
        COUNT(DISTINCT order_id) AS orders
    FROM order_fact
    WHERE order_status = 'delivered'
      AND gmv IS NOT NULL
    GROUP BY customer_state
),
ranked AS (
    SELECT
        state,
        orders,
        gmv,
        ROW_NUMBER() OVER (ORDER BY gmv DESC) AS gmv_rank,
        SUM(gmv) OVER () AS total_gmv
    FROM st
)
SELECT
    gmv_rank,
    state,
    orders,
    ROUND(gmv, 2) AS gmv,
    ROUND(gmv * 100.0 / total_gmv, 2) AS share_pct,
    ROUND(SUM(gmv) OVER (ORDER BY gmv DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
          * 100.0 / total_gmv, 2) AS cum_share_pct
FROM ranked
ORDER BY gmv_rank;
