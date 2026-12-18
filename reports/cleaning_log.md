# 清洗日志（自动生成）

- 脚本：`src/02_clean.py`
- 分析窗口：2017-01-01 ~ 2018-08-31

```text
[orders] 读入 99,441 行；状态分布 top3：{'delivered': 96478, 'shipped': 1107, 'canceled': 625}
[items] R2 剔除异常明细 4 行（涉及 3 个订单）
[items] 保留 112,646 行明细；商品品类覆盖 74 个；unknown 占比 1.42%
[fact] 订单级事实表 99,441 行；有明细的订单 98,663 行
[window] 全量 99,441 单 → 分析窗口 2017-01-01~2018-08-31 内 99,091 单（剔除 350 单）
[valid] delivered 且金额完整 96,210 单，GMV 合计 15,372,797.15，客单价 159.78
[output] orders_clean.csv 99,441 行 / order_items_clean.csv 112,275 行 / order_fact.csv 99,091 行
```
