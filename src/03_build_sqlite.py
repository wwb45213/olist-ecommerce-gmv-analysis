"""
03_build_sqlite.py —— 建立分析用数据库（分析阶段·准备）
------------------------------------------------------------
作用：
    把清洗结果与必要的原始表写入一个 SQLite 文件，让后续 SQL 分析
    可以真实执行、可复现，而不是只贴一段没跑过的 SQL。

输入：data/processed/order_fact.csv、order_items_clean.csv
      data/raw 下的 customers / products / sellers / payments / reviews / translation
输出：data/processed/olist.db

运行：python src/03_build_sqlite.py
------------------------------------------------------------
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
DB = PROC / "olist.db"

# 表名 -> 来源（清洗表或原始表）
SOURCES = {
    "order_fact": PROC / "order_fact.csv",
    "order_items": PROC / "order_items_clean.csv",
    "customers": RAW / "olist_customers_dataset.csv",
    "products": RAW / "olist_products_dataset.csv",
    "sellers": RAW / "olist_sellers_dataset.csv",
    "payments": RAW / "olist_order_payments_dataset.csv",
    "reviews": RAW / "olist_order_reviews_dataset.csv",
    "category_translation": RAW / "product_category_name_translation.csv",
}

# 建索引的字段：JOIN 与 GROUP BY 高频列
INDEXES = [
    ("order_fact", "order_id"),
    ("order_fact", "purchase_month"),
    ("order_fact", "customer_unique_id"),
    ("order_fact", "customer_state"),
    ("order_items", "order_id"),
    ("order_items", "category_en"),
]


def main() -> None:
    if DB.exists():
        print(f"检测到已有数据库，先删除重建：{DB.name}")
        DB.unlink()

    conn = sqlite3.connect(DB)
    try:
        for table, path in SOURCES.items():
            df = pd.read_csv(path)
            df.to_sql(table, conn, index=False, if_exists="replace")
            print(f"导入 {table:<20} {len(df):>7,} 行")

        for table, col in INDEXES:
            conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_{col} ON {table}({col})")
        conn.commit()

        # 自检：确认 SQL 引擎支持窗口函数（LAG/SUM OVER），否则拆解类 SQL 跑不了
        ver = conn.execute("select sqlite_version()").fetchone()[0]
        win = conn.execute("select lag(1) over (order by 1)").fetchone()
        print(f"SQLite 版本 {ver}｜窗口函数可用：{'是' if win is not None else '否'}")
    finally:
        conn.close()

    print(f"数据库就绪 -> {DB}  ({DB.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
