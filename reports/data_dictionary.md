# 数据字典与指标口径

> 项目：巴西电商 Olist 销售额波动归因分析
> 数据源类型：公开数据集（Kaggle `olistbr/brazilian-ecommerce`，CC BY-NC-SA 4.0）
> 本次获取渠道：hf-mirror 镜像 `bulutttt/olist-raw-data`（字节数与 Kaggle 原始包一致）
> 清洗脚本：`src/02_clean.py`｜清洗日志：`reports/cleaning_log.md`

## 一、原始表一览

| 表 | 行数 | 粒度 | 一句话说明 |
| --- | --- | --- | --- |
| `olist_orders_dataset` | 99,441 | 一行一订单 | 订单主表，含状态与 5 个时间戳 |
| `olist_order_items_dataset` | 112,650 | 一行一订单商品 | 商品金额、运费、卖家 |
| `olist_order_payments_dataset` | 103,886 | 一行一支付流水 | 支付方式、分期数 |
| `olist_order_reviews_dataset` | 99,224 | 一行一评价 | 评分 1-5 |
| `olist_products_dataset` | 32,951 | 一行一商品 | 品类、尺寸重量 |
| `olist_customers_dataset` | 99,441 | 一行一订单客户 | `customer_id` 是订单级，`customer_unique_id` 才是人 |
| `olist_sellers_dataset` | 3,095 | 一行一卖家 | 卖家所在州 |
| `product_category_name_translation` | 71 | 一行一品类 | 葡语→英语品类名 |
| `olist_geolocation_dataset` | 1,000,163 | 一行一邮编点 | 经纬度，本期不使用 |

## 二、核心字段说明

### order_fact（订单级事实表，分析主力表）

| 字段 | 含义 | 备注 |
| --- | --- | --- |
| `order_id` | 订单号 | 主键 |
| `customer_unique_id` | 客户真实 ID | **复购判定必须用它**，`customer_id` 每单都不同 |
| `customer_state` | 客户所在州 | 地区维度，巴西 27 个州 |
| `order_status` | 订单状态 | delivered 占 97.0% |
| `order_purchase_timestamp` | 下单时间 | 时间维度基准 |
| `purchase_month` | 下单年月 | 格式 `YYYY-MM` |
| `gmv` | 订单 GMV | `sum(price + freight_value)` |
| `goods_amount` / `freight_amount` | 商品金额 / 运费 | 用于看运费占比 |
| `item_count` | 订单内商品件数 | 平均 1.14 件 |
| `seller_cnt` | 订单涉及卖家数 | >1 说明跨店下单 |
| `main_category` | 主品类 | 订单内金额最高的品类（英文名） |
| `delivery_days` | 实际配送天数 | 签收 − 下单，负数置空 |
| `estimated_days` | 承诺配送天数 | 承诺签收 − 下单 |
| `is_late` | 是否超时 | 实际签收 > 承诺签收；未签收为 NA |
| `review_score` | 订单评分 | 一单多评取均值 |
| `is_new_customer` | 是否新客 | 同一 `customer_unique_id` 的首单 |

### order_items（明细表）

`order_id` / `order_item_id` / `product_id` / `seller_id` / `seller_state` / `category_en` / `price` / `freight_value` / `item_total`

## 三、指标口径（对外统一说法）

| 指标 | 口径定义 | 为什么这么定 |
| --- | --- | --- |
| **GMV** | `sum(price + freight_value)`，限 `order_status='delivered'` | 含运费更接近平台成交额；只算已签收避免把取消/在途算进业绩 |
| **订单数** | `count(distinct order_id)` | 以订单为分析单元 |
| **客单价 AOV** | GMV / 订单数 | 与订单数一起构成 GMV 的两个乘数 |
| **环比增长** | (本月 − 上月) / 上月 | 看月度波动 |
| **品类 GMV 占比** | 品类 GMV / 总 GMV | 结构分析 |
| **累计占比** | 按 GMV 降序累计 / 总 GMV | 帕累托：判断头部品类集中度 |
| **CR5（州）** | Top5 州 GMV / 总 GMV | 地区集中度 |
| **平均配送天数** | `mean(delivery_days)`，仅 delivered | 履约效率 |
| **准时率** | 未超时订单数 / 已签收订单数 | `is_late = False` 占比 |
| **复购率** | 订单数 ≥2 的 `customer_unique_id` 数 / 总客户数 | 存量健康度 |
| **平均评分** | `mean(review_score)` | 体验结果指标 |

## 四、清洗规则与影响

| 规则 | 处理 | 影响 |
| --- | --- | --- |
| R1 时间字段 | 统一转 datetime，无法解析置空 | — |
| R2 异常运费期限 | 剔除 `shipping_limit_date` 晚于下单 1 年以上的明细 | 删除 4 行 / 3 单 |
| R3 品类缺失 | 610 个商品填 `unknown` | unknown 占明细 1.42% |
| R4 分析窗口 | 2017-01-01 ~ 2018-08-31 | 剔除 350 单（首尾不完整月份） |
| R5 GMV 口径 | 明细 `price + freight_value` 加总到订单 | 有效 GMV 1,537.28 万 |
| R6 主品类 | 订单内金额最高品类 | 少量订单归为 unknown |
| R7 履约指标 | 配送天数、准时标记 | 未签收订单不参与 |

## 五、口径易错点（面试常被追问）

1. **`customer_id` ≠ 客户**：它是订单级 ID，一单一个；算复购必须用 `customer_unique_id`。
2. **GMV 要不要含运费**：含运费是本项目选择，报告里必须写清楚，否则和别人的数字对不上。
3. **分析窗口外推**：2016 年与 2018-09/10 数据不完整，任何趋势结论只对 2017-01~2018-08 成立。
4. **相关性不是因果**：配送时长与评分的关系是相关，不能直接说"配送慢导致差评"，中间还有品类、价格等因素。
5. **一单多品类**：主品类取金额最高者，会导致部分 GMV 在品类归因时被归到单一品类，需在报告中说明。
