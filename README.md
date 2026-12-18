# 巴西电商 Olist 销售额波动归因分析

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-3.0-150458?logo=pandas&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite_3.45-003B57?logo=sqlite&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3.11-11557C)
![License](https://img.shields.io/badge/License-MIT-green)

用 2017-01 ~ 2018-08 的 9.6 万条有效订单，回答一个问题：**平台 GMV 的月度波动，是订单量在变还是客单价在变，又集中在哪些品类和地区？**

面向**数据分析师**岗位的作品集项目，完整覆盖取数 → 清洗 → 分析 → 可视化 → 报告 → 复盘六阶段，全部代码可复现。

---

## 项目速览

| 项 | 内容 |
| --- | --- |
| 分析目标 | 指标异动归因（GMV 波动拆解） |
| 数据规模 | 9 张表 / 99,441 订单 / 112,650 明细 / 96,210 有效订单 |
| 分析窗口 | 2017-01 ~ 2018-08（20 个完整月） |
| 技术栈 | Python · pandas · SQL（SQLite）· matplotlib · seaborn |
| 产出 | 10 个 SQL 脚本 · 6 个 Python 脚本 · 8 张图表 · 1 份完整报告 |

### 这个项目体现的能力

| 能力项 | 具体体现 | 对应岗位要求 |
| --- | --- | --- |
| **SQL** | 多表 JOIN、窗口函数（`LAG` / `ROW_NUMBER` / 累计求和）、CTE 拆解 | 数据分析师核心项 |
| **指标体系建设** | 定义 GMV / AOV / 慢件率 / 超时率 / 复购率等 11 个指标口径 | 口径统一能力 |
| **业务分析框架** | 量价拆解、帕累托分析、CR5 集中度、归因下钻 | 分析思维 |
| **数据清洗** | 缺失 / 异常 / 类型统一 / 窗口截断，4 条规则全部记账 | 工程规范 |
| **可视化表达** | 8 张图，标题即结论，双轴 / 帕累托 / 分箱对比 | 报告呈现 |
| **结论落地** | 从「相关」到「可执行建议」，并主动标注局限 | 业务沟通 |

> 数据处理的每一步都有日志与口径文档，可逐条追溯：[数据字典](reports/data_dictionary.md) ｜ [清洗日志](reports/cleaning_log.md)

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

---

## 图表预览

| 大盘趋势 | 量价拆解 |
| :---: | :---: |
| ![月度GMV](figures/fig1_monthly_gmv.png) | ![环比拆解](figures/fig2_mom_decomposition.png) |
| **品类帕累托** | **地区集中度** |
| ![品类帕累托](figures/fig3_category_pareto.png) | ![州分布](figures/fig4_state_top10.png) |
| **履约与评分** | **复购结构** |
| ![配送评分](figures/fig5_delivery_score.png) | ![复购](figures/fig6_repeat_customers.png) |
| **慢件归因** | **慢件趋势** |
| ![履约归因](figures/fig7_delivery_route.png) | ![慢件趋势](figures/fig8_delivery_trend.png) |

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
├── sql/                          # 10 个分析脚本（含窗口函数）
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
├── figures/                      # 8 张图表（150 dpi）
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

