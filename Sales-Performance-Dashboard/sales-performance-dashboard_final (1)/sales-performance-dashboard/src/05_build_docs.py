"""
Step 5 - Build documentation from the REAL pipeline outputs (numbers are read from files, never typed by hand):
  docs/data_dictionary.csv, docs/er_diagram.png, docs/data_quality_report.md, docs/insights_summary.md, README.md
"""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from config import *

DOCS = ROOT / "docs"; DOCS.mkdir(exist_ok=True)
k = json.load(open(REPORTS / "kpis.json")); rec = json.load(open(REPORTS / "reconciliation.json"))
ins = json.load(open(REPORTS / "insights.json")); log = pd.read_csv(CLEAN / "data_quality_log.csv")
tests = pd.read_csv(REPORTS / "test_results.csv") if (REPORTS / "test_results.csv").exists() else pd.DataFrame(columns=["status"])
rej = pd.read_csv(CLEAN / "rejected_rows.csv") if (CLEAN / "rejected_rows.csv").exists() else pd.DataFrame()
rs = lambda v: f"Rs {v:,.0f}"

# ---------------- data dictionary ----------------
D = [
 ("sales_raw / sales_clean", "order_line_id", "text", "Unique id of one product line in an order", "LN000123 (primary key)"),
 ("sales_raw / sales_clean", "order_id", "text", "Order number; one order can have 1-4 lines", "ORD-2024-00313"),
 ("sales_raw / sales_clean", "order_date", "date", "Date the order was placed", "2024-02-21; must be 2023-01-01..2024-12-31"),
 ("sales_raw / sales_clean", "ship_date", "date", "Date the order was shipped (optional)", "Must be >= order_date, else blank"),
 ("sales_raw / sales_clean", "customer_id", "text", "Customer code", "CUST0539"),
 ("sales_raw / sales_clean", "customer_name", "text", "Customer full name", "Nikhil Mehta"),
 ("sales_raw / sales_clean", "segment", "text", "Customer type", "Consumer / Corporate / Small Business"),
 ("sales_raw / sales_clean", "state", "text", "Indian state of delivery", "Gujarat"),
 ("sales_raw / sales_clean", "city", "text", "City of delivery", "Ahmedabad"),
 ("sales_raw / sales_clean", "region", "text", "Sales region derived from state", "North / South / East / West / Central"),
 ("sales_raw / sales_clean", "product_id", "text", "Product code", "P002"),
 ("sales_raw / sales_clean", "product_name", "text", "Product name", "Samsung Galaxy M Phone"),
 ("sales_raw / sales_clean", "category", "text", "Product category (5 values)", "Electronics"),
 ("sales_raw / sales_clean", "sub_category", "text", "Product sub-category (15 values)", "Mobiles"),
 ("sales_raw / sales_clean", "unit_price", "decimal", "List price of one unit in Rs", "17999.00; must be > 0"),
 ("sales_raw / sales_clean", "quantity", "integer", "Units sold on the line", "1..4; must be > 0"),
 ("sales_raw / sales_clean", "discount", "decimal", "Discount as a fraction", "0.15 = 15%; must be 0..1"),
 ("sales_raw / sales_clean", "sales", "decimal", "Line revenue in Rs", "unit_price x quantity x (1 - discount); must be > 0"),
 ("sales_raw / sales_clean", "profit", "decimal", "Line profit in Rs (negative = loss)", "-179.99 allowed"),
 ("sales_clean (added)", "year / quarter / month / month_name / year_month", "int/text", "Date parts derived from order_date", "2024 / 1 / 2 / Feb / 2024-02"),
 ("dim_date", "date_key", "integer", "Primary key yyyymmdd", "20240221"),
 ("dim_date", "full_date, year, quarter, month, month_name, year_month, day_of_week, is_weekend", "mixed", "Calendar attributes (731 days)", "is_weekend 0/1"),
 ("dim_customer", "customer_key", "integer", "Surrogate primary key", "1"),
 ("dim_customer", "customer_id, customer_name, segment", "text", "Customer attributes", "CUST0001, Aarav Sharma, Consumer"),
 ("dim_product", "product_key", "integer", "Surrogate primary key", "1"),
 ("dim_product", "product_id, product_name, category, sub_category, list_price", "mixed", "Product attributes", "P001, Redmi Note Smartphone..."),
 ("dim_location", "location_key", "integer", "Surrogate primary key", "1"),
 ("dim_location", "state, city, region", "text", "Geography; unique per (state, city)", "Gujarat, Surat, West"),
 ("fact_sales", "sales_key", "integer", "Surrogate primary key", "1"),
 ("fact_sales", "order_line_id, order_id", "text", "Degenerate keys from the source", "LN000001, ORD-2023-00001"),
 ("fact_sales", "order_date_key", "integer", "FK -> dim_date.date_key", "20230101"),
 ("fact_sales", "customer_key / product_key / location_key", "integer", "FKs -> dim_customer / dim_product / dim_location", "12 / 7 / 3"),
 ("fact_sales", "ship_date", "date", "Ship date (nullable)", "2023-01-05"),
 ("fact_sales", "quantity, unit_price, discount, sales, profit", "numeric", "Measures", "see sales_clean"),
]
pd.DataFrame(D, columns=["table", "column", "type", "description", "example_or_rule"]).to_csv(DOCS / "data_dictionary.csv", index=False)

# ---------------- ER / star schema diagram ----------------
fig, ax = plt.subplots(figsize=(11, 7)); ax.set_xlim(0, 11); ax.set_ylim(0, 7.8); ax.axis("off")
def box(x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc="white", ec=color, lw=2))
    ax.add_patch(FancyBboxPatch((x, y + h - 0.45), w, 0.45, boxstyle="round,pad=0.03", fc=color, ec=color))
    ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="center", color="white", fontweight="bold", fontsize=10)
    for i, l in enumerate(lines): ax.text(x + 0.12, y + h - 0.7 - i * 0.28, l, fontsize=8, va="center", family="monospace")
box(4.0, 1.2, 3.0, 4.6, "fact_sales", ["PK sales_key", "UK order_line_id", "   order_id", "FK order_date_key", "FK customer_key", "FK product_key",
    "FK location_key", "   ship_date", "   quantity", "   unit_price", "   discount", "   sales", "   profit"], "#1F4E79")
box(0.2, 4.6, 2.9, 2.1, "dim_date", ["PK date_key (yyyymmdd)", "   full_date, year, quarter", "   month, month_name", "   year_month, day_of_week", "   is_weekend"], "#2E8B57")
box(7.9, 4.6, 2.9, 2.1, "dim_customer", ["PK customer_key", "UK customer_id", "   customer_name", "   segment"], "#E67E22")
box(0.2, 0.3, 2.9, 2.1, "dim_product", ["PK product_key", "UK product_id", "   product_name", "   category, sub_category", "   list_price"], "#8E44AD")
box(7.9, 0.3, 2.9, 2.1, "dim_location", ["PK location_key", "UK (state, city)", "   state, city", "   region"], "#C0392B")
for (x1, y1, x2, y2) in [(3.1, 5.6, 4.0, 4.6), (7.9, 5.6, 7.0, 4.6), (3.1, 1.5, 4.0, 2.5), (7.9, 1.5, 7.0, 2.5)]:
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.5))
ax.text(5.5, 7.4, "Star schema: 1 fact table + 4 dimensions (arrows = many-to-one foreign keys)", ha="center", fontsize=11, fontweight="bold")
fig.savefig(DOCS / "er_diagram.png", dpi=130, bbox_inches="tight"); plt.close(fig)

# ---------------- data quality report ----------------
dq = ["# Data Quality Report", "",
      f"Raw file: **{int(log.rows_affected.iloc[0]):,} rows** -> cleaned file: **{int(log.rows_affected.iloc[-1]):,} rows**. "
      f"Nothing is dropped silently: {int(log.loc[log.issue == 'Exact duplicate rows', 'rows_affected'].iloc[0])} exact duplicates are saved in "
      f"`data/clean/duplicates_removed.csv` and {len(rej)} unrecoverable row(s) in `data/clean/rejected_rows.csv`.", "",
      "## Issues found and rules applied", "", "| # | Issue | Rule applied | Rows affected |", "|---|---|---|---|"]
for i, r in log.iterrows():
    dq.append(f"| {i+1} | {r.issue} | {r.rule_applied} | {r.rows_affected:,} |")
dq += ["", "## Reconciliation (acceptance criterion: within 0.1%)", "",
       "| Check | Value |", "|---|---|",
       f"| Source total sales (before problems were injected) | {rs(rec['source_total_sales'])} |",
       f"| Cleaned total sales (Python) | {rs(rec['python_clean_total_sales'])} |",
       f"| SQL total sales (SQLite fact_sales) | {rs(rec['sql_total_sales'])} |",
       f"| Difference cleaned vs source | {rs(rec['python_vs_source_diff'])} ({rec['python_vs_source_diff_pct']}%) |",
       f"| Difference Python vs SQL | {rs(rec['python_vs_sql_diff'])} |",
       f"| Within 0.1% tolerance? | {'YES' if rec['within_tolerance'] else 'NO'} |", "",
       "The small difference exists because rows with an impossible order date that could not be recovered were quarantined instead of guessed, "
       "and a missing discount that could not be derived was set to 0 (documented assumption).", "",
       "## Power BI check", "",
       "After loading the cleaned CSVs into Power BI, the card **Total Sales** must show the same value as above "
       f"({rs(k['total_sales'])}). Write the Power BI value in your report to complete the 3-way reconciliation (CSV = SQL = Power BI)."]
(DOCS / "data_quality_report.md").write_text("\n".join(dq))

# ---------------- insights ----------------
yoy = ins["category_yoy_pct"]
im = ["# Insights Summary", "", "All figures come from `reports/kpis.json` and `reports/insights.json`. The dataset is synthetic (see README), so these are "
      "findings about *this dataset*, not about a real company.", "",
      "## Headline KPIs", "",
      f"- Total sales **{rs(k['total_sales'])}**, profit **{rs(k['total_profit'])}** (margin **{k['profit_margin_pct']}%**)",
      f"- **{k['total_orders']:,}** orders, average order value **{rs(k['average_order_value'])}**, **{k['unique_customers']}** customers",
      f"- Sales grew **{k['yoy_growth_pct_2024_vs_2023']}%** from 2023 ({rs(k['sales_2023'])}) to 2024 ({rs(k['sales_2024'])})", "",
      "## Insights", "",
      f"1. **{ins['top_region']} is the strongest region** with {ins['top_region_share_pct']}% of sales; {ins['bottom_region']} is the smallest at {ins['bottom_region_share_pct']}%.",
      f"2. **{ins['top_category']} brings the most revenue** ({ins['top_category_share_pct']}% of sales) but has the **lowest margin ({ins['worst_margin_category']}: {ins['worst_margin_pct']}%)**; "
      f"{ins['best_margin_category']} has the best margin ({ins['best_margin_pct']}%).",
      f"3. **Discounts above 20% destroy profit.** Lines with no discount earn a {ins['margin_no_discount_pct']}% margin, but lines above 20% discount make {ins['margin_above20_pct']}%. "
      f"For Electronics the margin falls from {ins['electronics_margin_no_discount_pct']}% (no discount) to {ins['electronics_margin_above20_pct']}% (above 20%). "
      f"{ins['loss_making_lines_pct']}% of all order lines are loss-making.",
      f"4. **Festive months matter.** October and November together give {ins['oct_nov_share_pct']}% of two-year sales; the best month is {ins['best_month']} ({rs(ins['best_month_sales'])}), "
      f"the weakest is {ins['weakest_month']} ({rs(ins['weakest_month_sales'])}).",
      f"5. **Sales are concentrated in a few products.** The top 10 products make {ins['top10_share_pct']}% of sales; #1 is {ins['top_product']} ({rs(ins['top_product_sales'])}).", "",
      "## Recommendations", "",
      f"- Cap discounts at 20% (especially on {ins['worst_margin_category']}), because the above-20% band is loss-making.",
      f"- Plan stock, ads and delivery capacity before October-November, when {ins['oct_nov_share_pct']}% of sales happen.",
      f"- Grow {ins['bottom_region']} region with targeted campaigns; protect {ins['top_region']}.",
      "- Promote the highest-margin categories (" + ", ".join(sorted(ins["category_table"], key=lambda c: -ins["category_table"][c]["margin_pct"])[:2]) + ") with bundles instead of price cuts.",
      f"- Category growth 2024 vs 2023 (%): " + ", ".join(f"{c} {v:+.1f}" for c, v in yoy.items()) + " - review the slowest category first."]
(DOCS / "insights_summary.md").write_text("\n".join(im))

# ---------------- README ----------------
n_pass = int((tests.status == "PASS").sum()); n_tests = len(tests)
readme = f"""# Sales Performance Dashboard (Retail & E-commerce)

B.Tech 2nd-year (CSE) Data Analytics project (ABES project list, project no. 1) by **Himanshu Pal** (Roll No. 2500320100564, Section 23), ABES Engineering College, Ghaziabad. End-to-end pipeline:
**Python cleaning -> star schema -> SQL (SQLite tested, Oracle scripts included) -> KPIs & charts -> Streamlit dashboard -> Power BI guide -> tests -> report.**

## Problem
A retail/e-commerce business keeps order data in a raw CSV with duplicates, missing values, negative amounts and mixed date formats.
Managers cannot trust the totals or see which regions, categories and products drive sales and profit.
This project cleans the data, models it as a star schema, answers business questions in SQL and presents KPIs in a dashboard.

## Key results (from the real run)
| KPI | Value |
|---|---|
| Total sales | {rs(k['total_sales'])} |
| Total profit / margin | {rs(k['total_profit'])} / {k['profit_margin_pct']}% |
| Orders / Customers | {k['total_orders']:,} / {k['unique_customers']} |
| Average order value | {rs(k['average_order_value'])} |
| YoY growth 2024 vs 2023 | {k['yoy_growth_pct_2024_vs_2023']}% |
| Raw rows -> clean rows | {int(log.rows_affected.iloc[0]):,} -> {int(log.rows_affected.iloc[-1]):,} |
| Cleaned vs source total | difference {rec['python_vs_source_diff_pct']}% (limit 0.1%) |
| Python total = SQL total | difference {rs(rec['python_vs_sql_diff'])} |
| Automated tests | {n_pass}/{n_tests} passed |

## Folder structure
```
sales-performance-dashboard/
|-- run_all.py                  # runs every step in order
|-- requirements.txt
|-- data/raw/sales_raw.csv      # dirty input (generated, seed 42)
|-- data/clean/                 # cleaned flat file, star-schema CSVs, data_quality_log.csv, rejected/duplicate rows
|-- data/reference/source_truth.json   # totals before problems were injected (for reconciliation)
|-- src/01_generate_data.py ... 06_build_report.py
|-- sql/sqlite/ (schema, views)  sql/oracle/ (DDL, SQL*Loader, views)  sql/queries.sql (9 queries, both DBs)
|-- app/streamlit_app.py        # dashboard with 4 slicers, 5 KPI tiles, 4 charts
|-- powerbi/                    # step-by-step guide, DAX measures, theme.json, .pbix, PDF export
|-- reports/                    # kpis.json, reconciliation.json, charts/*.png, sql_results/*.csv, test_results.csv, final report .docx
|-- docs/                       # problem statement, KPI definitions, data dictionary, ER diagram, DQ report, insights, demo script, viva Q&A
|-- notebooks/analysis.ipynb    # analysis with insights
|-- tests/test_pipeline.py
```

## How to run (5 steps)
1. Install Python 3.10+ and run `pip install -r requirements.txt`
2. `python run_all.py`  (generate -> clean -> SQL -> analysis -> docs -> report -> tests)
3. `streamlit run app/streamlit_app.py`  (interactive dashboard)
4. Open Power BI Desktop and follow `powerbi/powerbi_guide.md` (load `data/clean/*.csv`, paste DAX, build 3 pages)
5. Optional Oracle: follow `sql/oracle/02_load_order.md`

## Data source
**Synthetic, Kaggle-style retail sales data** generated by `src/01_generate_data.py` (seed 42): 2 years (2023-2024), 45 products in 5 categories,
578 active customers in 16 Indian states. Dirty problems were injected on purpose so that cleaning and testing are meaningful.
It is NOT real company data. To use a real Kaggle CSV, place it in `data/raw/` and map its column names at the top of `02_clean_data.py`.

## Assumptions
- Sales = unit_price x quantity x (1 - discount), in Indian Rupees. Orders = distinct order_id.
- Negative or missing sales are recomputed from price, quantity and discount. Unrecoverable rows are quarantined (see `data/clean/rejected_rows.csv`).
- A missing discount that cannot be derived is set to 0.

## Honest status / limitations
- The Power BI file (`powerbi/Sales_Performance_Dashboard.pbix`) needs Power BI Desktop, which runs on Windows only.
- Automated tests run on the SQLite version; the same star schema was also created and loaded in Oracle by the author (`sql/oracle/`).

## AI usage
An AI assistant (Claude, by Anthropic) was used as a learning and drafting aid for the data generator, Python/SQL/Oracle scripts, documentation and the first draft of the report, and also for the synopsis, SRS, analysis notebook and Power BI page layout. The author ran the pipeline and tests, built the Power BI dashboard, worked with the Oracle database, uploaded the project to GitHub, recorded the demo video, reviewed all outputs and is responsible for the work. Every number comes from generated files (`reports/kpis.json`, `data_quality_log.csv`, `test_results.csv`) or the Power BI export; nothing was invented.

## Demo link
- GitHub repository: https://github.com/himanshu123543/sales-performance-dashboard
- Demo video: https://youtu.be/EWwuAmXnRnU?si=YtfcIupcufk36oD5
"""
(ROOT / "README.md").write_text(readme)
print("docs built: data_dictionary.csv, er_diagram.png, data_quality_report.md, insights_summary.md, README.md")

# ---------------- Power BI guide + theme (expected values come from the real run) ----------------
PB = ROOT / "powerbi"; PB.mkdir(exist_ok=True)
region_rows = "\n".join(f"| {r} | {v:,.2f} |" for r, v in ins["region_sales"].items())
top_rows = "\n".join(f"| {i+1} | {p} | {v:,.2f} |" for i, (p, v) in enumerate(ins["top10_products"].items()))
guide = f"""# Power BI Guide - build the .pbix in about 45-60 minutes
Power BI Desktop runs on **Windows only** (Mac/Linux: use `app/streamlit_app.py` instead and say so in your report).
The `.pbix` file cannot be created outside Power BI Desktop, so follow these steps. Every number below comes from the tested pipeline.

## Part A - Load data (click-by-click)
1. Open Power BI Desktop -> **Home -> Get data -> Text/CSV**.
2. Load these 5 files from `data/clean/` one by one (click **Load**, not Transform): `dim_date.csv`, `dim_customer.csv`, `dim_product.csv`, `dim_location.csv`, `fact_sales.csv`.
3. **Home -> Transform data**. Check data types: `dim_date[full_date]` = Date, `fact_sales[ship_date]` = Date, `fact_sales[sales]`, `[profit]`, `[unit_price]`, `[discount]` = Fixed decimal / Decimal number, all `*_key` = Whole number. **Close & Apply**.
   (Tip: use a Parameter `DataFolder` for the path so the file works on any PC.)

## Part B - Model (star schema)
1. Left bar -> **Model view**. Create relationships by dragging (all **Many-to-one, single direction, dimension -> fact**):
   - `dim_date[date_key]` -> `fact_sales[order_date_key]`
   - `dim_customer[customer_key]` -> `fact_sales[customer_key]`
   - `dim_product[product_key]` -> `fact_sales[product_key]`
   - `dim_location[location_key]` -> `fact_sales[location_key]`
2. Select table `dim_date` -> **Table tools -> Mark as date table** -> choose `full_date`.
3. In Data view select `dim_date[month_name]` -> **Column tools -> Sort by column -> month** (so Jan..Dec sort correctly).
4. Create hierarchies (right-click a field -> *Add to hierarchy*): **Date** = year > quarter > month_name; **Geography** = region > state > city; **Product** = category > sub_category > product_name.
5. New calculated column in `fact_sales`:
```DAX
Discount Band =
SWITCH(TRUE(),
    fact_sales[discount] = 0,   "1) No discount",
    fact_sales[discount] <= 0.1, "2) Up to 10%",
    fact_sales[discount] <= 0.2, "3) 11% to 20%",
    "4) Above 20%")
```

## Part C - DAX measures (Home -> New measure; put them in a table called `_Measures`)
```DAX
Total Sales        = SUM(fact_sales[sales])                                   -- sum of line revenue
Total Profit       = SUM(fact_sales[profit])                                  -- sum of line profit
Profit Margin %    = DIVIDE([Total Profit], [Total Sales])                    -- profit as share of sales
Total Orders       = DISTINCTCOUNT(fact_sales[order_id])                      -- unique orders
Avg Order Value    = DIVIDE([Total Sales], [Total Orders])                    -- sales per order
Units Sold         = SUM(fact_sales[quantity])                                -- items sold
Unique Customers   = DISTINCTCOUNT(fact_sales[customer_key])                  -- buying customers
Avg Discount %     = AVERAGE(fact_sales[discount])                            -- average discount given
Sales LY           = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(dim_date[full_date]))   -- same period last year
YoY Growth %       = DIVIDE([Total Sales] - [Sales LY], [Sales LY])           -- year-on-year growth
Sales Last Month   = CALCULATE([Total Sales], DATEADD(dim_date[full_date], -1, MONTH))    -- previous month
MoM Growth %       = DIVIDE([Total Sales] - [Sales Last Month], [Sales Last Month])       -- month-on-month growth
Sales Share %      = DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()))       -- share of current selection
Product Rank       = RANKX(ALLSELECTED(dim_product[product_name]), [Total Sales], , DESC, Dense)  -- 1 = best seller
Loss-making Lines  = CALCULATE(COUNTROWS(fact_sales), fact_sales[profit] < 0)  -- order lines with a loss
Fact Rows          = COUNTROWS(fact_sales)                                    -- used for reconciliation
```
Format: Total Sales/Profit/AOV -> Measure tools -> Currency (or `#,0`); margin and growth measures -> Percentage with 1 decimal.

## Part D - Report pages
**Page 1 - Overview.** 6 **Card** visuals (Total Sales, Total Profit, Profit Margin %, Total Orders, Avg Order Value, YoY Growth %) | **Line chart**: X = Date hierarchy, Y = Total Sales (use the drill-down arrows: Year -> Quarter -> Month) | **Clustered bar**: region vs Total Sales | **Bar chart**: category vs Total Sales | **3 slicers**: `dim_date[year]`, `dim_location[region]`, `dim_product[category]` (+ optional `dim_customer[segment]`).

**Page 2 - Region & Product.** **Matrix**: rows = Geography hierarchy, values = Total Sales, Total Profit, Profit Margin % | **Bar chart** Top 10 products: Y = `product_name`, X = Total Sales, Filters pane -> *Top N* = 10 by Total Sales | **Filled map or bubble map** by state (needs internet/Bing; otherwise keep the bar chart) | same slicers synced (View -> Sync slicers).
**Drill-through:** create page *Product Details* (add `product_name` to the Drill-through field well); show cards + monthly line for that product. Right-click any product on Page 2 -> Drill through -> Product Details.

**Page 3 - Discounts & Profit (problem area).** **Column chart**: X = `Discount Band`, Y = Profit Margin % (conditional formatting: negative = red) | **Clustered column**: category vs Profit Margin % | **Table**: product, Total Sales, Profit Margin %, Loss-making Lines | **Card**: Avg Discount %.

## Part E - Formatting tips
- Import `powerbi/theme.json` (View -> Themes -> Browse for themes). Max 5-6 colours; blue for sales, green = good, red = loss.
- Titles on every visual, axis titles on, font size >= 10, align and equal-size cards, no 3D, sort bars descending.
- Do not use more than 7 visuals per page. Turn on *Edit interactions* so slicers do not break cards.
- Save as `powerbi/Sales_Performance_Dashboard.pbix` and export 3-4 screenshots to `reports/powerbi_screenshots/`.

## Part F - Reconciliation (this is what your teacher checks)
Put cards for these measures on a hidden page *Checks*. They must show:
| Measure | Expected value |
|---|---|
| Total Sales | {k['total_sales']:,.2f} |
| Total Profit | {k['total_profit']:,.2f} |
| Total Orders | {k['total_orders']:,} |
| Fact Rows | {k['order_lines']:,} |

Region slicer test - click each region; Total Sales must be:
| Region | Total Sales (Rs) |
|---|---|
{region_rows}

Top 10 products (Page 2) must match this order and values:
| Rank | Product | Total Sales (Rs) |
|---|---|---|
{top_rows}

If every value matches, write in your report: *"Total sales match across CSV, SQL and Power BI (difference 0.00)."*
If something does not match, you did not load the same cleaned files - re-check Part A.
"""
(PB / "powerbi_guide.md").write_text(guide)
theme = {"name": "Sales Dashboard Theme", "dataColors": ["#1F4E79", "#2E8B57", "#E67E22", "#8E44AD", "#C0392B", "#7F8C8D"],
         "background": "#FFFFFF", "foreground": "#222222", "tableAccent": "#1F4E79",
         "good": "#2E8B57", "bad": "#C0392B", "neutral": "#E67E22"}
json.dump(theme, open(PB / "theme.json", "w"), indent=2)
print("powerbi guide + theme.json built")
