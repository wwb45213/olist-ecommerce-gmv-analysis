-- ============================================================
-- 01_monthly_overview.sql —— 月度大盘：GMV、订单数、客单价、环比
-- 口径：仅 delivered 且 gmv 非空；窗口 2017-01 ~ 2018-08
-- 回答：这条业务线的规模怎么走的？有没有异常月份？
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
)
SELECT
    purchase_month,
    orders,
    ROUND(gmv, 2) AS gmv,
    ROUND(aov, 2) AS aov,
    -- 环比：用窗口函数取上一月，业务里最常用的趋势表达
    ROUND((gmv - LAG(gmv) OVER (ORDER BY purchase_month))
          / LAG(gmv) OVER (ORDER BY purchase_month) * 100, 2) AS gmv_mom_pct,
    ROUND((orders - LAG(orders) OVER (ORDER BY purchase_month))
          * 1.0 / LAG(orders) OVER (ORDER BY purchase_month) * 100, 2) AS orders_mom_pct
FROM base
ORDER BY purchase_month;
