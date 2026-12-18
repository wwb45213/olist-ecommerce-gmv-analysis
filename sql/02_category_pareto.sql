-- ============================================================
-- 02_category_pareto.sql —— 品类结构：GMV 占比与累计占比（帕累托）
-- 回答：GMV 是否集中在少数品类？头部品类贡献多少？
-- 说明：main_category 取订单内金额最高的品类（见数据字典 R6）
-- ============================================================
WITH cat AS (
    SELECT
        main_category,
        SUM(gmv)                 AS gmv,
        COUNT(DISTINCT order_id) AS orders
    FROM order_fact
    WHERE order_status = 'delivered'
      AND gmv IS NOT NULL
    GROUP BY main_category
)
SELECT
    main_category,
    orders,
    ROUND(gmv, 2) AS gmv,
    -- 单品类占比
    ROUND(gmv * 100.0 / SUM(gmv) OVER (), 2) AS share_pct,
    -- 累计占比：按 GMV 降序累加，用来判断 20% 品类贡献多少 GMV
    ROUND(SUM(gmv) OVER (ORDER BY gmv DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
          * 100.0 / SUM(gmv) OVER (), 2) AS cum_share_pct
FROM cat
ORDER BY gmv DESC;
