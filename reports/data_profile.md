# 原始数据体检报告（自动生成）

- 数据目录：`data/raw/`
- 生成脚本：`src/01_profile.py`

## olist_orders_dataset.csv

- 行数：**99,441**　列数：**8**　完全重复行：**0**
- 时间范围：order_purchase_timestamp: 2016-09-04 ~ 2018-10-17（有效 99,441 条）；order_delivered_customer_date: 2016-10-11 ~ 2018-10-17（有效 96,476 条）

| 字段 | 类型 |
| --- | --- |
| order_id | str |
| customer_id | str |
| order_status | str |
| order_purchase_timestamp | str |
| order_approved_at | str |
| order_delivered_carrier_date | str |
| order_delivered_customer_date | str |
| order_estimated_delivery_date | str |

| 缺失字段 | 缺失率 |
| --- | --- |
| order_delivered_customer_date | 2.98% |
| order_delivered_carrier_date | 1.79% |
| order_approved_at | 0.16% |

## olist_order_items_dataset.csv

- 行数：**112,650**　列数：**7**　完全重复行：**0**
- 时间范围：shipping_limit_date: 2016-09-19 ~ 2020-04-09（有效 112,650 条）

| 字段 | 类型 |
| --- | --- |
| order_id | str |
| order_item_id | int64 |
| product_id | str |
| seller_id | str |
| shipping_limit_date | str |
| price | float64 |
| freight_value | float64 |

无缺失值。

## olist_order_payments_dataset.csv

- 行数：**103,886**　列数：**5**　完全重复行：**0**

| 字段 | 类型 |
| --- | --- |
| order_id | str |
| payment_sequential | int64 |
| payment_type | str |
| payment_installments | int64 |
| payment_value | float64 |

无缺失值。

## olist_order_reviews_dataset.csv

- 行数：**99,224**　列数：**7**　完全重复行：**0**
- 时间范围：review_creation_date: 2016-10-02 ~ 2018-08-31（有效 99,224 条）

| 字段 | 类型 |
| --- | --- |
| review_id | str |
| order_id | str |
| review_score | int64 |
| review_comment_title | str |
| review_comment_message | str |
| review_creation_date | str |
| review_answer_timestamp | str |

| 缺失字段 | 缺失率 |
| --- | --- |
| review_comment_title | 88.34% |
| review_comment_message | 58.70% |

## olist_products_dataset.csv

- 行数：**32,951**　列数：**9**　完全重复行：**0**

| 字段 | 类型 |
| --- | --- |
| product_id | str |
| product_category_name | str |
| product_name_lenght | float64 |
| product_description_lenght | float64 |
| product_photos_qty | float64 |
| product_weight_g | float64 |
| product_length_cm | float64 |
| product_height_cm | float64 |
| product_width_cm | float64 |

| 缺失字段 | 缺失率 |
| --- | --- |
| product_category_name | 1.85% |
| product_name_lenght | 1.85% |
| product_description_lenght | 1.85% |
| product_photos_qty | 1.85% |
| product_weight_g | 0.01% |
| product_length_cm | 0.01% |
| product_height_cm | 0.01% |
| product_width_cm | 0.01% |

## olist_customers_dataset.csv

- 行数：**99,441**　列数：**5**　完全重复行：**0**

| 字段 | 类型 |
| --- | --- |
| customer_id | str |
| customer_unique_id | str |
| customer_zip_code_prefix | int64 |
| customer_city | str |
| customer_state | str |

无缺失值。

## olist_sellers_dataset.csv

- 行数：**3,095**　列数：**4**　完全重复行：**0**

| 字段 | 类型 |
| --- | --- |
| seller_id | str |
| seller_zip_code_prefix | int64 |
| seller_city | str |
| seller_state | str |

无缺失值。

## product_category_name_translation.csv

- 行数：**71**　列数：**2**　完全重复行：**0**

| 字段 | 类型 |
| --- | --- |
| product_category_name | str |
| product_category_name_english | str |

无缺失值。

## olist_geolocation_dataset.csv

- 行数：**1,000,163**　列数：**5**　完全重复行：**261,831**

| 字段 | 类型 |
| --- | --- |
| geolocation_zip_code_prefix | int64 |
| geolocation_lat | float64 |
| geolocation_lng | float64 |
| geolocation_city | str |
| geolocation_state | str |

无缺失值。
