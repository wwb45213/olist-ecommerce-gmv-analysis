"""
06_visualize.py —— 主图表生成（可视化阶段）
------------------------------------------------------------
作用：
    用 matplotlib + seaborn 生成 6 张可直接放进作品集的图，
    每张图只讲一件事，标题即结论。

规范：
    - 金额统一用「万元」，避免坐标轴出现 1e6 这种难读的科学计数
    - 中文用微软雅黑；负号正常显示
    - 每张图只保留必要的标注，不堆信息

输入：data/processed/sql_results/*.csv
输出：figures/fig1~fig6*.png（150 dpi）

运行：python src/06_visualize.py
------------------------------------------------------------
"""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "data" / "processed" / "sql_results"
FIG = ROOT / "figures"

# ---------- 全局样式 ----------
sns.set_theme(style="whitegrid", context="talk")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DengXian"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["axes.titlesize"] = 15

C_MAIN, C_ALT, C_NEG, C_POS = "#2E5C8A", "#E8A33D", "#C0392B", "#27AE60"

# 金额轴：元 -> 万元
wan = FuncFormatter(lambda x, _: f"{x / 1e4:,.0f}万")


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RES / name)


def strip_prefix(s: pd.Series) -> pd.Series:
    """去掉分箱标签前的序号（'1. 0-3天' -> '0-3天'），排序仍按原索引"""
    return s.astype(str).map(lambda v: re.sub(r"^\d+\.\s*", "", v))


def fig1_monthly() -> None:
    """图1：月度 GMV 与订单量"""
    df = load("01_monthly_overview.csv")
    fig, ax1 = plt.subplots(figsize=(12, 5.4))

    ax1.bar(df["purchase_month"], df["gmv"], color=C_MAIN, alpha=0.85, label="GMV（万元）")
    ax1.yaxis.set_major_formatter(wan)
    ax1.set_ylabel("GMV（含运费）")
    ax1.tick_params(axis="x", rotation=45)
    ax1.set_ylim(0, df["gmv"].max() * 1.28)   # 留出标注空间

    ax2 = ax1.twinx()
    ax2.plot(df["purchase_month"], df["orders"], color=C_ALT, marker="o", lw=2.2, label="订单数（右轴）")
    ax2.set_ylabel("订单数")
    ax2.grid(False)

    peak = df.loc[df["gmv"].idxmax()]
    ax1.annotate(f"{peak['purchase_month']} 峰值\nGMV {peak['gmv'] / 1e4:,.0f}万 / {peak['orders']:,} 单",
                 xy=(peak["purchase_month"], peak["gmv"]),
                 xytext=(0, 46), textcoords="offset points", ha="center", fontsize=10,
                 color=C_NEG,
                 arrowprops=dict(arrowstyle="->", color=C_NEG, lw=1.2))

    ax1.set_title("图1｜月度 GMV 与订单量：规模持续上行，增速主要来自单量", pad=14)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False)
    fig.savefig(FIG / "fig1_monthly_gmv.png")
    plt.close(fig)


def fig2_decomp() -> None:
    """图2：环比拆解——订单量效应 vs 客单价效应"""
    df = load("04_mom_decomposition.csv")
    fig, ax = plt.subplots(figsize=(12, 5.4))
    x = list(range(len(df)))
    w = 0.4

    ax.bar([i - w / 2 for i in x], df["volume_effect"], width=w, color=C_MAIN, label="订单量效应")
    ax.bar([i + w / 2 for i in x], df["price_effect"], width=w, color=C_ALT, alpha=0.9, label="客单价效应")
    ax.plot(x, df["gmv_change"], color=C_NEG, marker="o", lw=1.8, label="GMV 净变化")

    ax.axhline(0, color="black", lw=0.8)
    ax.yaxis.set_major_formatter(wan)
    ax.set_xticks(x)
    ax.set_xticklabels(df["purchase_month"], rotation=45)
    ax.set_ylabel("金额变化")
    ax.set_ylim(df[["volume_effect", "price_effect", "gmv_change"]].min().min() * 1.35,
                df[["volume_effect", "price_effect", "gmv_change"]].max().max() * 1.45)
    ax.set_title("图2｜GMV 环比拆解：涨跌主要由订单量决定，客单价是次要变量", pad=14)
    ax.legend(frameon=False, ncol=3, loc="upper center")
    fig.savefig(FIG / "fig2_mom_decomposition.png")
    plt.close(fig)


def fig3_pareto() -> None:
    """图3：品类帕累托"""
    df = load("02_category_pareto.csv").head(15)
    fig, ax1 = plt.subplots(figsize=(12.5, 5.6))

    ax1.bar(df["main_category"], df["gmv"], color=C_MAIN, alpha=0.85, label="品类 GMV（万元）")
    ax1.yaxis.set_major_formatter(wan)
    ax1.set_ylabel("GMV")
    ax1.tick_params(axis="x", rotation=55)
    for lbl in ax1.get_xticklabels():
        lbl.set_ha("right")

    ax2 = ax1.twinx()
    ax2.plot(df["main_category"], df["cum_share_pct"], color=C_NEG, marker="o", lw=2, label="累计占比（右轴）")
    ax2.set_ylabel("累计 GMV 占比（%）")
    ax2.set_ylim(0, 112)
    ax2.grid(False)

    ax2.axhline(80, color=C_POS, ls="--", lw=1)
    # 标签放在最右侧空白处，避免压在柱子上
    ax2.text(len(df) - 1, 84, "80% 参考线", color=C_POS, fontsize=10, ha="right")

    ax1.set_title("图3｜品类帕累托：Top15 品类吃掉大部分 GMV，头部效应明显", pad=14)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="center right", frameon=False)
    fig.savefig(FIG / "fig3_category_pareto.png")
    plt.close(fig)


def fig4_state() -> None:
    """图4：州 GMV Top10"""
    df = load("03_state_contribution.csv").head(10).sort_values("gmv")
    fig, ax = plt.subplots(figsize=(10, 5.6))
    bars = ax.barh(df["state"], df["gmv"], color=C_MAIN, alpha=0.9)
    ax.xaxis.set_major_formatter(wan)
    ax.set_xlabel("GMV（万元）")
    ax.set_xlim(0, df["gmv"].max() * 1.18)

    for b, (_, row) in zip(bars, df.iterrows()):
        ax.text(b.get_width() * 1.015, b.get_y() + b.get_height() / 2,
                f"{row['share_pct']:.1f}%", va="center", fontsize=10)

    ax.set_title("图4｜GMV 州分布 Top10：SP 单州占 37%，CR5 达 73%", pad=14)
    fig.savefig(FIG / "fig4_state_top10.png")
    plt.close(fig)


def fig5_delivery() -> None:
    """图5：配送时长分箱 vs 平均评分"""
    df = load("05_delivery_experience.csv")
    labels = strip_prefix(df["days_bucket"])
    fig, ax1 = plt.subplots(figsize=(11, 5.6))

    ax1.bar(labels, df["orders"], color=C_MAIN, alpha=0.85, label="订单数")
    ax1.set_ylabel("订单数")
    ax1.set_ylim(0, df["orders"].max() * 1.18)

    ax2 = ax1.twinx()
    ax2.plot(labels, df["avg_score"], color=C_ALT, marker="o", lw=2.2, label="平均评分（右轴）")
    ax2.set_ylim(1.6, 5.2)
    ax2.grid(False)

    for i, v in enumerate(df["avg_score"]):
        ax2.annotate(f"{v:.2f}", (i, v), textcoords="offset points", xytext=(0, 10),
                     ha="center", fontsize=10, color=C_ALT)

    ax1.set_title("图5｜配送时长 vs 平均评分：>30 天组仅 2.16 分（相关性，非因果）", pad=14)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right", frameon=False)
    fig.savefig(FIG / "fig5_delivery_score.png")
    plt.close(fig)


def fig6_repeat() -> None:
    """图6：客户频次结构（客户数占比 vs GMV 占比）"""
    df = load("06_customer_repeat.csv")
    labels = strip_prefix(df["order_bucket"])
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    x = list(range(len(df)))
    w = 0.38

    ax.bar([i - w / 2 for i in x], df["customer_share_pct"], width=w, color=C_MAIN, label="客户数占比")
    ax.bar([i + w / 2 for i in x], df["gmv_share_pct"], width=w, color=C_ALT, label="GMV 占比")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 112)

    # 第一组柱子很高，后面几组极小，数值直接标在柱顶
    for i, (a, b) in enumerate(zip(df["customer_share_pct"], df["gmv_share_pct"])):
        ax.text(i - w / 2, a + 2, f"{a:.1f}%", ha="center", fontsize=10)
        ax.text(i + w / 2, b + 2, f"{b:.1f}%", ha="center", fontsize=10)

    ax.set_title("图6｜客户频次结构：97% 客户仅买 1 单，复购客户仅贡献 5.6% GMV", pad=14)
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(FIG / "fig6_repeat_customers.png")
    plt.close(fig)


def fig7_delivery_route() -> None:
    """图7：履约归因——跨州件 vs 同州件 + 最慢品类"""
    route = load("07_delivery_route.csv")
    cat = load("08_delivery_by_category.csv").head(8)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.6),
                                   gridspec_kw={"width_ratios": [1, 1.7], "wspace": 0.42})

    # 左：同州 vs 跨州（跨州=问题所在，用红色；同州=健康，用绿色）
    colors = [C_NEG if r == "跨州" else C_POS for r in route["route"]]
    bars = ax1.bar(route["route"], route["slow_rate_pct"], color=colors, alpha=0.9, width=0.55)
    ax1.set_title("同州 vs 跨州：慢件率差 5.9 倍", fontsize=13, pad=10)
    ax1.set_ylim(0, max(route["slow_rate_pct"]) * 1.35)
    for b, (_, row) in zip(bars, route.iterrows()):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6,
                 f"{row['slow_rate_pct']:.1f}%\n均 {row['avg_days']:.1f} 天\n{int(row['orders']):,} 单",
                 ha="center", fontsize=10)

    # 右：最慢品类 Top8（下划线换空格，避免标签过长挤到左图）
    cat_sorted = cat.sort_values("slow_rate_pct")
    names = cat_sorted["main_category"].str.replace("_", " ", regex=False)
    ax2.barh(names, cat_sorted["slow_rate_pct"], color=C_MAIN, alpha=0.9)
    ax2.set_title("慢件率最高的 8 个品类（≥300 单）", fontsize=13, pad=10)
    ax2.set_xlim(0, cat_sorted["slow_rate_pct"].max() * 1.3)
    for i, (_, row) in enumerate(cat_sorted.iterrows()):
        ax2.text(row["slow_rate_pct"] + 0.4, i, f"{row['slow_rate_pct']:.1f}%（{row['avg_days']:.0f} 天）",
                 va="center", fontsize=9)

    fig.suptitle("图7｜履约归因：慢件主要来自跨州运输与大件品类", fontsize=15, y=1.02)
    fig.savefig(FIG / "fig7_delivery_route.png")
    plt.close(fig)


def fig8_delivery_trend() -> None:
    """图8：慢件率的时间分布——问题集中在 2017-11 至 2018-03"""
    df = load("10_delivery_trend.csv")
    fig, ax1 = plt.subplots(figsize=(12, 5.4))

    ax1.bar(df["purchase_month"], df["slow_rate_pct"], color=C_MAIN, alpha=0.85, label="慢件率（>21 天）")
    ax1.set_ylabel("慢件率（%）")
    ax1.tick_params(axis="x", rotation=45)
    ax1.set_ylim(0, df["slow_rate_pct"].max() * 1.4)

    ax2 = ax1.twinx()
    ax2.plot(df["purchase_month"], df["avg_days"], color=C_ALT, marker="o", lw=2.2, label="平均配送天数（右轴）")
    ax2.set_ylim(5, 19)
    ax2.grid(False)

    # 标出恶化窗口：2017-11 ~ 2018-03
    bad = df[df["purchase_month"].between("2017-11", "2018-03")]
    if len(bad):
        ax1.axvspan(bad.index[0] - 0.5, bad.index[-1] + 0.5, color=C_NEG, alpha=0.10)
        ax1.text((bad.index[0] + bad.index[-1]) / 2, df["slow_rate_pct"].max() * 1.28,
                 "恶化窗口 2017-11 ~ 2018-03", ha="center", color=C_NEG, fontsize=10)

    ax1.set_title("图8｜慢件率的月度分布：旺季爆仓期大幅恶化，2018-06 后恢复", pad=14)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False)
    fig.savefig(FIG / "fig8_delivery_trend.png")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    for fn in (fig1_monthly, fig2_decomp, fig3_pareto, fig4_state,
               fig5_delivery, fig6_repeat, fig7_delivery_route, fig8_delivery_trend):
        fn()
        print(f"已生成 {fn.__name__}")
    print(f"图表目录 -> {FIG}")


if __name__ == "__main__":
    main()
