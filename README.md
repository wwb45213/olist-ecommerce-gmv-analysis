# 巴西电商 Olist 销售额波动归因分析

用 2017-01 ~ 2018-08 的 9.6 万条有效订单，回答一个问题：**平台 GMV 的月度波动，是订单量在变还是客单价在变，又集中在哪些品类和地区？**

面向**数据分析师**岗位的作品集项目，完整覆盖取数 → 清洗 → 分析 → 可视化 → 报告 → 复盘六阶段，全部代码可复现。

---

## 核心结论

| # | 结论 | 关键数字 |
| --- | --- | --- |
| 1 | 规模高速增长 | 20 个月 GMV 从 12.7 万增至 98.5 万；同期 1-8 月 **同比 +143.4%** |
| 2 | 增长由「量」驱动 | 19 次环比中 15 次订单量效应占优，平均解释 **69.8%** 的 GMV 变化；客单价稳定在 160（标准差 7.47）|
| 3 | 品类与地区双集中 | Top5 品类占 **39.4%**，前 20% 品类占 **76.5%**；SP 单州占 **37.4%**，CR5 达 **73.2%** |
| 4 | 履约是体验最大变量 | 配送 ≤7 天评分 4.41，>30 天跌至 **2.16**，该组超时率 **84.7%** |
| 5 | 复购是短板 | **97.0%** 客户仅买 1 单，复购客户仅贡献 5.6% GMV |
| 6 | 慢件可归因 | 跨州件慢件率 **16.2%**（同州 2.8%，5.9 倍）；office_furniture 慢件率 **34.1%**；旺季（2017-11~2018-03）慢件率峰值 **24%** |

> 全部为**相关关系**结论，未做因果识别；详见 [分析报告](reports/analysis_report.md) 第六节。

![月度GMV](figures/fig1_monthly_gmv.png)
![环比拆解](figures/fig2_mom_decomposition.png)
![品类帕累托](figures/fig3_category_pareto.png)
![履约归因](figures/fig7_delivery_route.png)
![慢件趋势](figures/fig8_delivery_trend.png)

---

## 目录结构

```text
dsh_data_work/
├── data/
│   ├── raw/                      # 9 个原始 CSV（只读，不进版本库）
│   └── processed/                # 清洗结果、SQLite 库、SQL 结果表
│       ├── order_fact.csv        # ★ 订单级事实表（分析主力）
│       ├── order_items_clean.csv # 明细表
│       ├── orders_clean.csv      # 订单主表
│       ├── olist.db              # 供 SQL 分析使用的数据库
│       └── sql_results/          # 每个 SQL 的输出结果
├── sql/                          # 6 个分析脚本（含窗口函数）
│   ├── 01_monthly_overview.sql
│   ├── 02_category_pareto.sql
│   ├── 03_state_contribution.sql
│   ├── 04_mom_decomposition.sql  # 环比归因核心：量价拆解
│   ├── 05_delivery_experience.sql
│   ├── 06_customer_repeat.sql
│   ├── 07_delivery_route.sql        # 同州 vs 跨州（窗口函数取主卖家）
│   ├── 08_delivery_by_category.sql  # 品类慢件率
│   ├── 09_delivery_by_seller_state.sql
│   └── 10_delivery_trend.sql        # 月度时效趋势
├── src/                          # Python 流水线，按编号顺序执行
│   ├── 01_profile.py             # 数据体检
│   ├── 02_clean.py               # 清洗与订单级建模
│   ├── 03_build_sqlite.py        # 建库
│   ├── 04_run_sql.py             # 批量跑 SQL
│   ├── 05_metrics.py             # 指标汇总
│   └── 06_visualize.py           # 图表生成
├── figures/                      # 6 张主图（150 dpi）
├── reports/
│   ├── data_profile.md           # 体检报告
│   ├── data_dictionary.md        # 数据字典与指标口径
│   ├── cleaning_log.md           # 清洗日志
│   ├── metrics_summary.md        # 核心指标汇总
│   ├── analysis_report.md        # ★ 完整分析报告
│   └── career_pack.md            # 简历要点 + 面试讲稿
└── requirements.txt
```

---

## 方法要点

**1. 环比归因用「量价拆解」而非拍脑袋**

```text
GMV = 订单数 × 客单价
ΔGMV = (O₁ − O₀) × A₀  +  O₁ × (A₁ − A₀)
         ↑ 订单量效应        ↑ 客单价效应
```

两项相加恰好等于变化额，无残差，可以直接判断某月涨跌的主因。对应 `sql/04_mom_decomposition.sql`。

**2. 分析窗口主动截断**

原始数据 2016-09 ~ 2018-10，但 2016 年多为个位数订单、2018-09/10 未采集完整，只保留 2017-01 ~ 2018-08，避免趋势被污染。

**3. 口径先定，再写 SQL**

GMV 是否含运费、复购用 `customer_unique_id` 还是 `customer_id`、主品类怎么取——全部写进 [数据字典](reports/data_dictionary.md)，保证数字前后一致。

---

## 环境与复现

- Python 3.11 / pandas 3.0.6 / matplotlib 3.11.2 / seaborn 0.13.2
- SQL 使用 SQLite 3.45（支持窗口函数），无需额外安装数据库

```bash
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
# 将 9 个原始 CSV 放入 data/raw/ 后依次执行：
python src/01_profile.py
python src/02_clean.py
python src/03_build_sqlite.py
python src/04_run_sql.py
python src/05_metrics.py
python src/06_visualize.py
```

---

## 数据来源与获取

原始数据不随仓库分发（体积约 126 MB，且版权归原平台），需自行下载：

**数据集**：[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)（Kaggle）
**许可**：CC BY-NC-SA 4.0，仅用于学习与作品集展示

下载后解压，把以下 9 个文件放入 `data/raw/`：

```text
olist_orders_dataset.csv                 17,654,914 字节
olist_order_items_dataset.csv            15,438,671 字节
olist_order_payments_dataset.csv          5,777,138 字节
olist_order_reviews_dataset.csv          14,451,670 字节
olist_products_dataset.csv                2,379,446 字节
olist_customers_dataset.csv               9,033,957 字节
olist_sellers_dataset.csv                   174,703 字节
product_category_name_translation.csv         2,613 字节
olist_geolocation_dataset.csv            61,273,883 字节
```

> 文件大小可用于校验下载完整性；`olist_geolocation_dataset.csv` 在本期分析中未使用，但 `01_profile.py` 会一并体检。

数据齐备后，按「环境与复现」一节依次执行脚本即可完整复现全部结论与图表。

---

## 项目结构速览

| 目录 | 内容 |
| --- | --- |
| `src/` | 6 个 Python 脚本，按 01→06 顺序执行，构成完整数据流水线 |
| `sql/` | 10 个 SQL 分析脚本，每个只回答一个业务问题 |
| `figures/` | 8 张分析图表（脚本自动生成） |
| `reports/` | 分析报告、数据字典、清洗日志、指标汇总、求职包 |

---

## 免责与说明

- 本项目结论基于 2017-01 ~ 2018-08 的历史快照，不能外推到平台当前状况。
- 全部分析结果为**相关关系**，未做因果识别（详见报告第六节）。
- 代码采用 MIT 许可；数据集遵循 CC BY-NC-SA 4.0，商业使用请自行确认授权。

