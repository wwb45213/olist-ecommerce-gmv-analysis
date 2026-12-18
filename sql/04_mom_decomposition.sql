-- ============================================================
-- 04_mom_decomposition.sql —— 环比归因：GMV 变化拆成「订单数效应 + 客单价效应」
-- 原理：GMV = 订单数 × 客单价
--       ΔGMV = (O1 - O0) × A0 + O1 × (A1 - A0)
--       前半是订单量效应，后半是客单价效应，两项相加恰好等于 ΔGMV（无残差）
-- 回答：某月 GMV 涨/跌，是"买的人少了"还是"买得便宜了"？
-- ============================================================
WITH base AS (
    SELECT
        purchase_month,
        COUNT(DISTINCT order_id) AS orders,
        SUM(gmv)                 AS gmv,
        AVG(gmv)                 AS aov
    FROM order_fact
    WHERE order_status = 'delivered'
      AND gmv IS NOT NULL
    GROUP BY purchase_month
),
lagged AS (
    SELECT
        purchase_month,
        orders,
        gmv,
        aov,
        LAG(orders) OVER (ORDER BY purchase_month) AS prev_orders,
        LAG(gmv)    OVER (ORDER BY purchase_month) AS prev_gmv,
        LAG(aov)    OVER (ORDER BY purchase_month) AS prev_aov
    FROM base
)
SELECT
    purchase_month,
    ROUND(prev_gmv, 2) AS prev_gmv,
    ROUND(gmv, 2)      AS gmv,
    ROUND(gmv - prev_gmv, 2) AS gmv_change,
    ROUND((orders - prev_orders) * prev_aov, 2) AS volume_effect,
    ROUND(orders * (aov - prev_aov), 2)         AS price_effect,
    -- 两类效应的相对贡献度（占比），正负号即可看出主因
    ROUND((orders - prev_orders) * prev_aov * 100.0
          / NULLIF(gmv - prev_gmv, 0), 1) AS volume_share_pct,
    ROUND(orders * (aov - prev_aov) * 100.0
          / NULLIF(gmv - prev_gmv, 0), 1) AS price_share_pct
FROM lagged
WHERE prev_gmv IS NOT NULL
ORDER BY purchase_month;
