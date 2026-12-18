"""
01_profile.py —— 数据体检（取数阶段）
------------------------------------------------------------
作用：
    对 data/raw 下的原始 CSV 做只读体检，输出每个表的规模、字段类型、
    缺失情况、重复行、以及关键时间字段的范围，形成分析前的"数据底账"。

输入：data/raw/*.csv（只读，不修改）
输出：reports/data_profile.md（自动生成的体检报告）

运行：python src/01_profile.py
------------------------------------------------------------
"""

from pathlib import Path

import pandas as pd

# ---------- 路径配置：全部基于项目根目录，换机器也能跑 ----------
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORT = ROOT / "reports" / "data_profile.md"

# 需要体检的表（9 个原始 CSV）
TABLES = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
    "olist_geolocation_dataset.csv",
]

# 关键时间字段：用来判断数据统计窗口，避免把不完整月份算进趋势
TIME_COLS = {
    "olist_orders_dataset.csv": ["order_purchase_timestamp", "order_delivered_customer_date"],
    "olist_order_reviews_dataset.csv": ["review_creation_date"],
    "olist_order_items_dataset.csv": ["shipping_limit_date"],
}


def profile_table(path: Path) -> dict:
    """体检单张表，返回结构化结果（不修改任何数据）"""
    df = pd.read_csv(path)

    # 缺失率：只保留存在缺失的字段，避免报告冗长
    miss = df.isna().mean()
    miss = miss[miss > 0].sort_values(ascending=False)

    return {
        "table": path.name,
        "rows": len(df),
        "cols": df.shape[1],
        "dup_rows": int(df.duplicated().sum()),
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing": miss,
    }


def time_range(path: Path, cols: list[str]) -> str:
    """读取关键时间字段的最小/最大值，判断统计窗口"""
    df = pd.read_csv(path, usecols=lambda c: c in cols)
    parts = []
    for c in cols:
        if c in df.columns:
            s = pd.to_datetime(df[c], errors="coerce")
            if s.notna().any():
                parts.append(f"{c}: {s.min():%Y-%m-%d} ~ {s.max():%Y-%m-%d}（有效 {s.notna().sum():,} 条）")
    return "；".join(parts) if parts else "（无可解析时间）"


def main() -> None:
    if not RAW_DIR.exists():
        raise SystemExit(f"找不到原始数据目录：{RAW_DIR}")

    lines = ["# 原始数据体检报告（自动生成）", ""]
    lines.append(f"- 数据目录：`data/raw/`")
    lines.append(f"- 生成脚本：`src/01_profile.py`")
    lines.append("")

    for name in TABLES:
        path = RAW_DIR / name
        if not path.exists():
            lines += [f"## {name}", "", "> 文件缺失，跳过。", ""]
            continue

        r = profile_table(path)
        lines += [f"## {r['table']}", ""]
        lines.append(f"- 行数：**{r['rows']:,}**　列数：**{r['cols']}**　完全重复行：**{r['dup_rows']:,}**")

        if name in TIME_COLS:
            lines.append(f"- 时间范围：{time_range(path, TIME_COLS[name])}")

        # 字段与类型
        lines += ["", "| 字段 | 类型 |", "| --- | --- |"]
        for c in r["columns"]:
            lines.append(f"| {c} | {r['dtypes'][c]} |")

        # 缺失情况
        if len(r["missing"]) > 0:
            lines += ["", "| 缺失字段 | 缺失率 |", "| --- | --- |"]
            for c, v in r["missing"].items():
                lines.append(f"| {c} | {v:.2%} |")
        else:
            lines += ["", "无缺失值。"]

        lines.append("")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"体检完成 -> {REPORT}")


if __name__ == "__main__":
    main()
