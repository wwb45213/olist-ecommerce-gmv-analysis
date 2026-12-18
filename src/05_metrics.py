"""
05_metrics.py —— 核心指标汇总（分析阶段）
------------------------------------------------------------
作用：
    把散落在各 SQL 结果里的数字，汇总成一张"结论级"指标表，
    供分析报告与简历直接引用，避免每次手工抄数字。

输入：data/processed/sql_results/*.csv、data/processed/olist.db
输出：reports/metrics_summary.md

运行：python src/05_metrics.py
------------------------------------------------------------
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "olist.db"
RES = ROOT / "data" / "processed" / "sql_results"
REPORT = ROOT / "reports" / "metrics_summary.md"


def main() -> None:
    monthly = pd.read_csv(RES / "01_monthly_overview.csv")
    cat = pd.read_csv(RES / "02_category_pareto.csv")
    state = pd.read_csv(RES / "03_state_contribution.csv")
    deliv = pd.read_csv(RES / "05_delivery_experience.csv")
    rep = pd.read_csv(RES / "06_customer_repeat.csv")
    route = pd.read_csv(RES / "07_delivery_route.csv").set_index("route")
    cat_slow = pd.read_csv(RES / "08_delivery_by_category.csv").iloc[0]
    trend = pd.read_csv(RES / "10_delivery_trend.csv")

    conn = sqlite3.connect(DB)
    try:
        # 同比：只比 1-8 月，避免 2018 年缺 9-10 月导致失真
        yoy = pd.read_sql_query(
            """
            SELECT substr(purchase_month, 1, 4) AS yr,
                   SUM(gmv) AS gmv,
                   COUNT(DISTINCT order_id) AS orders
            FROM order_fact
            WHERE order_status = 'delivered' AND gmv IS NOT NULL
              AND substr(purchase_month, 6, 2) <= '08'
            GROUP BY yr ORDER BY yr
            """, conn)
        # 整体履约
        ops = pd.read_sql_query(
            """
            SELECT AVG(delivery_days) AS avg_days,
                   AVG(CASE WHEN is_late IN (1, 'True') THEN 1.0 ELSE 0 END) * 100 AS late_rate,
                   AVG(review_score) AS avg_score
            FROM order_fact
            WHERE order_status = 'delivered' AND delivery_days IS NOT NULL
            """, conn).iloc[0]
        # 慢件（>30 天）与快件（≤7 天）对比
        slow_fast = pd.read_sql_query(
            """
            SELECT CASE WHEN delivery_days <= 7 THEN 'fast' ELSE 'slow30' END AS grp,
                   COUNT(*) AS orders, AVG(review_score) AS score
            FROM order_fact
            WHERE order_status = 'delivered' AND delivery_days IS NOT NULL
              AND (delivery_days <= 7 OR delivery_days > 30)
            GROUP BY grp
            """, conn)
        # "一单多品类"订单占比：说明主品类归因的局限
        multi_cat = pd.read_sql_query(
            """
            SELECT AVG(cnt) AS avg_cat_per_order FROM (
                SELECT order_id, COUNT(DISTINCT category_en) AS cnt
                FROM order_items GROUP BY order_id
            )
            """, conn).iloc[0, 0]
    finally:
        conn.close()

    total_gmv = monthly["gmv"].sum()
    total_orders = monthly["orders"].sum()
    aov = total_gmv / total_orders

    peak = monthly.loc[monthly["gmv"].idxmax()]
    # SQLite substr 返回文本，统一转成字符串再比较
    yoy["yr"] = yoy["yr"].astype(str)
    y17 = yoy.loc[yoy["yr"] == "2017"].iloc[0]
    y18 = yoy.loc[yoy["yr"] == "2018"].iloc[0]
    yoy_pct = (y18["gmv"] - y17["gmv"]) / y17["gmv"] * 100

    # 品类集中度：Top5 与"前 20% 品类"
    top5_cum = cat["cum_share_pct"].iloc[4]
    n20 = max(1, int(round(len(cat) * 0.2)))
    top20_cum = cat["cum_share_pct"].iloc[n20 - 1]

    cr5 = state["cum_share_pct"].iloc[4]
    repeat_rate = rep["customer_share_pct"].iloc[1:].sum()
    repeat_gmv = rep["gmv_share_pct"].iloc[1:].sum()
    fast = slow_fast.loc[slow_fast["grp"] == "fast"].iloc[0]
    slow = slow_fast.loc[slow_fast["grp"] == "slow30"].iloc[0]

    # 履约归因：跨州 vs 同州、最慢品类、恶化期峰值、恢复期
    cross, same = route.loc["跨州"], route.loc["同州"]
    bad = trend[trend["purchase_month"].between("2017-11", "2018-03")]
    good = trend[trend["purchase_month"] >= "2018-06"]
    worst = trend.loc[trend["slow_rate_pct"].idxmax()]
    latest = trend.iloc[-1]

    lines = [
        "# 核心指标汇总（自动生成）",
        "",
        f"> 分析窗口：{monthly['purchase_month'].min()} ~ {monthly['purchase_month'].max()}"
        f"（{len(monthly)} 个月）｜口径见 `reports/data_dictionary.md`",
        "",
        "## 一、规模与增长",
        "",
        "| 指标 | 数值 |",
        "| --- | --- |",
        f"| GMV 合计 | {total_gmv:,.2f} |",
        f"| 订单数 | {total_orders:,} |",
        f"| 客单价 AOV | {aov:,.2f} |",
        f"| GMV 峰值月 | {peak['purchase_month']}（{peak['gmv']:,.2f}，{peak['orders']:,} 单）|",
        f"| 2017 年 1-8 月 GMV | {y17['gmv']:,.2f}（{y17['orders']:,} 单）|",
        f"| 2018 年 1-8 月 GMV | {y18['gmv']:,.2f}（{y18['orders']:,} 单）|",
        f"| 同期同比增长 | {yoy_pct:+.1f}% |",
        "",
        "## 二、结构集中度",
        "",
        "| 指标 | 数值 |",
        "| --- | --- |",
        f"| 品类数 | {len(cat)} |",
        f"| Top5 品类 GMV 占比 | {top5_cum:.2f}% |",
        f"| 前 20% 品类（{n20} 个）GMV 占比 | {top20_cum:.2f}% |",
        f"| 州 CR5（Top5 州 GMV 占比） | {cr5:.2f}% |",
        f"| GMV 第一州 | {state['state'].iloc[0]}（{state['share_pct'].iloc[0]:.2f}%）|",
        "",
        "## 三、履约与体验",
        "",
        "| 指标 | 数值 |",
        "| --- | --- |",
        f"| 平均配送天数 | {ops['avg_days']:.1f} 天 |",
        f"| 整体超时率 | {ops['late_rate']:.2f}% |",
        f"| 平均评分 | {ops['avg_score']:.2f} |",
        f"| 快件（≤7 天）平均评分 | {fast['score']:.2f}（{int(fast['orders']):,} 单）|",
        f"| 慢件（>30 天）平均评分 | {slow['score']:.2f}（{int(slow['orders']):,} 单）|",
        f"| 评分差 | {fast['score'] - slow['score']:.2f} 分 |",
        "",
        "## 四、客户结构",
        "",
        "| 指标 | 数值 |",
        "| --- | --- |",
        f"| 复购客户占比 | {repeat_rate:.2f}% |",
        f"| 复购客户 GMV 占比 | {repeat_gmv:.2f}% |",
        f"| 平均每单品类数 | {multi_cat:.2f} |",
        "",
        "## 五、履约归因",
        "",
        "| 指标 | 数值 |",
        "| --- | --- |",
        f"| 跨州订单占比 | {cross['orders'] / (cross['orders'] + same['orders']):.1%} |",
        f"| 跨州件 平均天数 / 慢件率 / 评分 | {cross['avg_days']:.1f} 天 / {cross['slow_rate_pct']:.2f}% / {cross['avg_score']:.2f} |",
        f"| 同州件 平均天数 / 慢件率 / 评分 | {same['avg_days']:.1f} 天 / {same['slow_rate_pct']:.2f}% / {same['avg_score']:.2f} |",
        f"| 慢件率倍数（跨州 / 同州） | {cross['slow_rate_pct'] / same['slow_rate_pct']:.1f} 倍 |",
        f"| 最慢品类（≥300 单） | {cat_slow['main_category']}（{cat_slow['slow_rate_pct']:.2f}%，均 {cat_slow['avg_days']:.1f} 天）|",
        f"| 慢件率峰值月 | {worst['purchase_month']}（{worst['slow_rate_pct']:.2f}%）|",
        f"| 恶化期（2017-11~2018-03）慢件率区间 | {bad['slow_rate_pct'].min():.1f}% ~ {bad['slow_rate_pct'].max():.1f}% |",
        f"| 恢复期（2018-06 起）平均天数 | {good['avg_days'].min():.1f} ~ {good['avg_days'].max():.1f} 天 |",
        f"| 最新月（{latest['purchase_month']}）慢件率 / 超时率 | {latest['slow_rate_pct']:.2f}% / {latest['late_rate_pct']:.2f}% |",
        "",
        "## 六、口述版结论（可直接背）",
        "",
        f"1. 2017-01 至 2018-08 平台累计 GMV {total_gmv:,.0f}，"
        f"同期 1-8 月同比增长 {yoy_pct:+.0f}%，规模仍在上行通道。",
        f"2. 增长几乎全部由**订单量**驱动：客单价长期在 {aov:,.0f} 上下小幅波动，"
        f"月度环比中订单量效应的解释力显著高于客单价效应。",
        f"3. 结构高度集中：Top5 品类贡献 {top5_cum:.0f}% GMV，"
        f"{state['state'].iloc[0]} 州单州贡献 {state['share_pct'].iloc[0]:.0f}%。",
        f"4. 履约是体验的强相关变量：配送 ≤7 天评分 {fast['score']:.2f}，"
        f">30 天骤降至 {slow['score']:.2f}，且慢件超时率极高。",
        f"5. 复购薄弱：仅 {repeat_rate:.1f}% 客户下过 2 单以上，"
        f"生意仍靠拉新，存量运营空间大。",
        "",
        "> 因果提醒：以上为**相关关系**。例如配送慢与低评分的关联中，还混有品类、"
        "价格、地区等混杂因素，不能直接判定因果，项目报告需保留该说明。",
        "",
    ]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
