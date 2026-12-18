"""
02_clean.py —— 清洗与订单级建模（清洗阶段）
------------------------------------------------------------
作用：
    把 data/raw 的 9 张原始表清洗并整合为 3 张分析用表，原始文件全程只读。

    1) orders_clean.csv      订单主表（时间字段已解析、补齐派生字段）
    2) order_items_clean.csv 订单明细表（已关联品类英文名、卖家州）
    3) order_fact.csv        订单级事实表（一张表搞定后续所有分析）

清洗规则（每条都在日志里记账，报告可复述）：
    R1 时间字段统一转 datetime，无法解析的置空
    R2 剔除 shipping_limit_date 晚于下单时间 1 年以上的异常明细行（数据错误）
    R3 商品品类缺失（610 个商品）填 "unknown"，不参与品类归因但保留 GMV
    R4 分析窗口限定 2017-01-01 ~ 2018-08-31：
       2016 年只有零星订单，2018-09/10 数据未采完，纳入会污染趋势
    R5 GMV 口径 = price + freight_value（商品金额 + 运费），明细粒度加总到订单
    R6 主品类 = 该订单内金额最高的品类
    R7 配送天数 = 签收时间 − 下单时间；准时率 = 签收 ≤ 承诺签收

输入：data/raw/*.csv（只读）
输出：data/processed/*.csv、reports/cleaning_log.md

运行：python src/02_clean.py
------------------------------------------------------------
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

WINDOW_START = "2017-01-01"
WINDOW_END = "2018-08-31"

LOG: list[str] = []


def log(msg: str) -> None:
    """同时打印并记录，便于事后回看每一步清洗动作"""
    print(msg)
    LOG.append(msg)


def load_orders() -> pd.DataFrame:
    """订单主表：解析时间字段 + 派生配送指标"""
    df = pd.read_csv(RAW / "olist_orders_dataset.csv")

    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for c in date_cols:
        df[c] = pd.to_datetime(df[c], errors="coerce")  # R1

    # 配送时长（天）：负数说明数据异常，置空
    df["delivery_days"] = (df["order_delivered_customer_date"] - df["order_purchase_timestamp"]).dt.days
    df.loc[df["delivery_days"] < 0, "delivery_days"] = pd.NA
    # 预计配送天数（承诺时效）
    df["estimated_days"] = (df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]).dt.days
    # 是否准时：实际签收日 ≤ 承诺签收日（用可空布尔型，未签收记为 NA）
    df["is_late"] = (df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]).astype("boolean")
    df.loc[df["order_delivered_customer_date"].isna(), "is_late"] = pd.NA

    df["purchase_month"] = df["order_purchase_timestamp"].dt.to_period("M").astype(str)

    log(f"[orders] 读入 {len(df):,} 行；状态分布 top3：{df['order_status'].value_counts().head(3).to_dict()}")
    return df


def load_items() -> pd.DataFrame:
    """订单明细：关联商品品类与卖家州，剔除时间异常行"""
    items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
    products = pd.read_csv(RAW / "olist_products_dataset.csv")
    trans = pd.read_csv(RAW / "product_category_name_translation.csv")
    sellers = pd.read_csv(RAW / "olist_sellers_dataset.csv")
    orders = pd.read_csv(RAW / "olist_orders_dataset.csv",
                         usecols=["order_id", "order_purchase_timestamp"])

    items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"], errors="coerce")  # R1

    # R2：运费期限晚于下单 1 年以上属于录入错误
    chk = items.merge(orders, on="order_id", how="left")
    chk["gap_days"] = (chk["shipping_limit_date"] - pd.to_datetime(chk["order_purchase_timestamp"])).dt.days
    bad_ids = chk.loc[chk["gap_days"] > 365, "order_id"].unique()
    n_before = len(items)
    items = items[~items["order_id"].isin(bad_ids)].copy()
    log(f"[items] R2 剔除异常明细 {n_before - len(items)} 行（涉及 {len(bad_ids)} 个订单）")

    # 品类：缺失填 unknown（R3），并映射英文名
    products["product_category_name"] = products["product_category_name"].fillna("unknown")
    trans = trans.rename(columns={"product_category_name_english": "category_en"})
    prod = products[["product_id", "product_category_name"]].merge(trans, on="product_category_name", how="left")
    prod["category_en"] = prod["category_en"].fillna(prod["product_category_name"])

    items = items.merge(prod, on="product_id", how="left")
    items["category_en"] = items["category_en"].fillna("unknown")

    # 金额（R5 明细口径）
    items["item_total"] = items["price"] + items["freight_value"]

    # 卖家州（拓展维度：发货地）
    items = items.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")

    log(f"[items] 保留 {len(items):,} 行明细；商品品类覆盖 "
        f"{items['category_en'].nunique()} 个；unknown 占比 {items['category_en'].eq('unknown').mean():.2%}")
    return items


def build_order_fact(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """订单级事实表：明细聚合 + 客户 + 评价，全部对齐到 order_id 粒度"""
    customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
    reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv",
                          usecols=["order_id", "review_score"])

    # 明细聚合到订单
    agg = items.groupby("order_id").agg(
        gmv=("item_total", "sum"),
        goods_amount=("price", "sum"),
        freight_amount=("freight_value", "sum"),
        item_count=("order_item_id", "count"),
        seller_cnt=("seller_id", "nunique"),
    ).reset_index()

    # 主品类（R6）：金额最高的品类
    by_cat = items.groupby(["order_id", "category_en"])["price"].sum().reset_index()
    main_cat = (by_cat.sort_values("price", ascending=False)
                      .drop_duplicates("order_id")[["order_id", "category_en"]]
                      .rename(columns={"category_en": "main_category"}))

    # 评价：一单多评取均值
    rev = reviews.groupby("order_id")["review_score"].mean().rename("review_score").reset_index()

    fact = (orders.merge(customers, on="customer_id", how="left")
                  .merge(agg, on="order_id", how="left")
                  .merge(main_cat, on="order_id", how="left")
                  .merge(rev, on="order_id", how="left"))

    fact["main_category"] = fact["main_category"].fillna("unknown")
    fact["item_count"] = fact["item_count"].fillna(0).astype(int)
    fact["seller_cnt"] = fact["seller_cnt"].fillna(0).astype(int)

    # 新老客标记：同一 customer_unique_id 在该表内首次出现为新客
    fact = fact.sort_values("order_purchase_timestamp")
    first_seen = fact.groupby("customer_unique_id")["order_purchase_timestamp"].transform("min")
    fact["is_new_customer"] = (fact["order_purchase_timestamp"] == first_seen)

    log(f"[fact] 订单级事实表 {len(fact):,} 行；有明细的订单 {fact['gmv'].notna().sum():,} 行")
    return fact


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    orders = load_orders()
    items = load_items()
    fact = build_order_fact(orders, items)

    # R4：切分析窗口
    n_all = len(fact)
    fact_w = fact[(fact["order_purchase_timestamp"] >= WINDOW_START)
                  & (fact["order_purchase_timestamp"] <= WINDOW_END)].copy()
    log(f"[window] 全量 {n_all:,} 单 → 分析窗口 {WINDOW_START}~{WINDOW_END} 内 {len(fact_w):,} 单"
        f"（剔除 {n_all - len(fact_w):,} 单）")

    # 有效订单（GMV 主线）：delivered 且有金额
    valid = fact_w[(fact_w["order_status"] == "delivered") & fact_w["gmv"].notna()].copy()
    log(f"[valid] delivered 且金额完整 {len(valid):,} 单，GMV 合计 {valid['gmv'].sum():,.2f}"
        f"，客单价 {valid['gmv'].mean():.2f}")

    items_w = items[items["order_id"].isin(fact_w["order_id"])]

    orders.to_csv(PROC / "orders_clean.csv", index=False, encoding="utf-8-sig")
    items_w.to_csv(PROC / "order_items_clean.csv", index=False, encoding="utf-8-sig")
    fact_w.to_csv(PROC / "order_fact.csv", index=False, encoding="utf-8-sig")

    log(f"[output] orders_clean.csv {len(orders):,} 行 / order_items_clean.csv {len(items_w):,} 行"
        f" / order_fact.csv {len(fact_w):,} 行")

    md = ["# 清洗日志（自动生成）", "", f"- 脚本：`src/02_clean.py`",
          f"- 分析窗口：{WINDOW_START} ~ {WINDOW_END}", "", "```text", *LOG, "```", ""]
    (REPORTS / "cleaning_log.md").write_text("\n".join(md), encoding="utf-8")
    print(f"清洗完成 -> {PROC}")


if __name__ == "__main__":
    main()
