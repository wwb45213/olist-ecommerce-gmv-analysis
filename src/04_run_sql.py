"""
04_run_sql.py —— 批量执行 SQL 分析并落表（分析阶段）
------------------------------------------------------------
作用：
    顺序执行 sql/ 目录下的分析脚本，每个脚本的结果存成 CSV，
    方便复现、贴报告、做图表数据源。

输入：sql/*.sql、data/processed/olist.db
输出：data/processed/sql_results/<脚本名>.csv

运行：python src/04_run_sql.py
------------------------------------------------------------
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "olist.db"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "data" / "processed" / "sql_results"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    try:
        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            sql = sql_file.read_text(encoding="utf-8")
            df = pd.read_sql_query(sql, conn)
            out = OUT_DIR / f"{sql_file.stem}.csv"
            df.to_csv(out, index=False, encoding="utf-8-sig")
            print(f"\n=== {sql_file.name}  ({len(df)} 行) ===")
            # 打印时控制列宽，避免终端里挤成一片
            with pd.option_context("display.width", 200, "display.max_columns", 20):
                print(df.head(8).to_string(index=False))
    finally:
        conn.close()
    print(f"\n全部结果已保存 -> {OUT_DIR}")


if __name__ == "__main__":
    main()
