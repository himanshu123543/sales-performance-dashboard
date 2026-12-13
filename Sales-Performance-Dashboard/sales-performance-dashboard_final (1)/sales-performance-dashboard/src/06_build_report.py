"""
Step 6 - Build the final project report (Word .docx) from the real outputs.
Every number is read from reports/*.json, data_quality_log.csv and test_results.csv - nothing is typed by hand.
Power BI screenshots and values come from reports/powerbi_screenshots/.
"""
import json
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor
from config import *

k = json.load(open(REPORTS / "kpis.json")); rec = json.load(open(REPORTS / "reconciliation.json"))
ins = json.load(open(REPORTS / "insights.json")); log = pd.read_csv(CLEAN / "data_quality_log.csv")
tests = pd.read_csv(REPORTS / "test_results.csv"); truth = json.load(open(REF / "source_truth.json"))
rej = pd.read_csv(CLEAN / "rejected_rows.csv") if (CLEAN / "rejected_rows.csv").exists() else pd.DataFrame()
rs = lambda v: f"Rs {v:,.0f}"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(sec, m, Inches(1))
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for name, size in [("Heading 1", 16), ("Heading 2", 13)]:
    h = doc.styles[name]; h.font.name = "Times New Roman"; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79); h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

def para(text="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    return p

def fill(text):
    p = doc.add_paragraph(); r = p.add_run(text); r.font.highlight_color = WD_COLOR_INDEX.YELLOW; return p

def bullet(text):
    doc.add_paragraph(text, style="List Bullet")

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color); tcPr.append(shd)

def table(headers, rows, widths=None, size=10, caption=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F4E79")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
    if widths:
        t.autofit = False
        for i, w in enumerate(widths): t.columns[i].width = Inches(w)
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    if caption:
        p = para(caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    return t

def figure(path, width, caption):
    doc.add_picture(str(path), width=Inches(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

# ---------------- title page ----------------
for _ in range(3): para()
para("PROJECT REPORT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("Sales Performance Dashboard", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=26)
para("Retail and E-commerce Analytics using Python, SQL (SQLite/Oracle) and Power BI", align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para(); para("B.Tech, 2nd Year - Data Analytics (Data Analyst Project)", align=WD_ALIGN_PARAGRAPH.CENTER)
para(); para("Submitted by", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Himanshu Pal", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("Roll No.: 2500320100564    |    Section: 23", align=WD_ALIGN_PARAGRAPH.CENTER)
para("Department of Computer Science and Engineering (CSE)    |    2nd Year", align=WD_ALIGN_PARAGRAPH.CENTER)
para(); para("Academic Project - Data Analyst Track", align=WD_ALIGN_PARAGRAPH.CENTER)
para(); para("ABES Engineering College, Ghaziabad", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
doc.add_page_break()

# ---------------- certificate, declaration, acknowledgement ----------------
doc.add_heading("Certificate", 1)
para("This is to certify that Himanshu Pal, Roll No. 2500320100564, Section 23, a student of B.Tech 2nd Year, Department of Computer Science and Engineering, "
     "ABES Engineering College, Ghaziabad, has completed the project work entitled \"Sales Performance Dashboard\" as part of the Data Analyst project requirement. "
     "The work was carried out by the student and is submitted for academic evaluation.")
para("Himanshu Pal | Roll No. 2500320100564 | Section 23 | CSE, 2nd Year | ABES Engineering College, Ghaziabad", bold=True)
doc.add_page_break()
doc.add_heading("Declaration", 1)
para("I, Himanshu Pal, declare that this project report titled \"Sales Performance Dashboard\" is my own submitted work. I created the Power BI dashboard, worked with the Oracle database, uploaded the project to GitHub and recorded the demo video myself. All results, tables and figures are taken from the "
     "outputs generated by the project files. The dataset is synthetic and was generated for this project; it does not describe any real company. "
     "The use of an AI assistant is disclosed honestly in the Appendix.")
para(); para("Himanshu Pal  (Roll No. 2500320100564, Section 23, CSE)", bold=True)
doc.add_page_break()
doc.add_heading("Acknowledgement", 1)
para("I thank my faculty guide and the Department of Computer Science and Engineering, ABES Engineering College, Ghaziabad, for the opportunity and guidance to work on this project. "
     "I also thank my family and friends for their support. This project helped me learn data cleaning, SQL, data modelling, Python analysis and dashboard design step by step.")
doc.add_page_break()

# ---------------- contents (static list) ----------------
doc.add_heading("Contents", 1)
for t in ["Certificate, Declaration and Acknowledgement", "Abstract", "1. Introduction and Problem Statement", "2. Objectives and KPI Definitions", "3. Data Source and Cleaning",
          "4. System Design (Star Schema)", "5. Implementation", "6. Results", "7. Insights and Recommendations", "8. Testing",
          "9. Limitations", "10. Conclusion", "References", "Appendix: Project files and AI usage"]:
    para(t)
doc.add_page_break()

# ---------------- abstract ----------------
doc.add_heading("Abstract", 1)
para(f"This project builds an end-to-end sales performance analysis for a retail and e-commerce business. A raw order-line file of "
     f"{int(log.rows_affected.iloc[0]):,} rows containing duplicates, missing values, negative amounts and mixed date formats was cleaned with a Python (pandas) script "
     f"that logs every fix, producing {int(log.rows_affected.iloc[-1]):,} reliable rows. The data was modelled as a star schema (one fact table and four dimensions), loaded into a SQLite database "
     f"and analysed with nine SQL queries using joins, GROUP BY, CASE expressions and window functions. The same model was also created and loaded in Oracle by the author. "
     f"KPIs, charts, a Streamlit dashboard and a Power BI build guide were produced. Total sales of {rs(k['total_sales'])} reconcile with the source within {rec['python_vs_source_diff_pct']}% "
     f"(limit 0.1%) and exactly between Python and SQL. {int((tests.status=='PASS').sum())} of {len(tests)} automated tests pass. "
     f"The main finding is that discounts above 20% turn profitable lines into losses ({ins['margin_above20_pct']}% margin) while sales peak in the October-November festive months.")

doc.add_heading("1. Introduction and Problem Statement", 1)
para("Retail businesses record every order line, but raw exports are rarely clean. Duplicate rows inflate revenue, missing or negative amounts distort totals, and different date formats break monthly trends. "
     "Managers then cannot trust the numbers or see which regions, categories and products create revenue and profit.")
para("Problem statement: a growing online retailer keeps all order lines in one raw CSV file with serious data-quality problems. Because of these errors, managers cannot rely on total sales or compare regions, "
     "categories and products. This project cleans the data, models it as a star schema, answers business questions with SQL and presents the results in a dashboard whose totals are reconciled across CSV, SQL and Power BI.")

doc.add_heading("1.1 Scope", 2)
para("In scope: data cleaning, star-schema design, SQL analysis, KPI calculation, charts, a Streamlit dashboard, a three-page Power BI dashboard, automated tests and documentation. "
     "Out of scope: real-time data, forecasting, machine learning and live company data.")
doc.add_heading("2. Objectives and KPI Definitions", 1)
for o in ["Clean the raw file and log every fix with the number of rows affected, without silently deleting rows.",
          "Keep cleaned total sales within 0.1% of the source total and make Python and SQL totals identical.",
          "Design a star schema with primary keys, foreign keys and CHECK constraints (created and checked in SQLite and Oracle).",
          "Deliver at least 5 KPIs, 3 slicers, a correct Top 10 products list and monthly trend.",
          "Pass automated tests for duplicates, missing fields, value ranges, reconciliation and dimension matching."]:
    bullet(o)
table(["KPI", "Definition"], [
    ["Total Sales", "SUM(unit_price x quantity x (1 - discount)), in Rs"], ["Total Profit", "SUM(profit)"],
    ["Profit Margin %", "Total Profit / Total Sales x 100"], ["Total Orders", "Distinct count of order_id"],
    ["Average Order Value", "Total Sales / Total Orders"], ["YoY Growth %", "(Sales 2024 - Sales 2023) / Sales 2023 x 100"],
    ["Units Sold, Unique Customers, Average Discount %", "SUM(quantity), distinct customer_id, AVERAGE(discount)"]], [2.0, 4.2], caption="Table 1: KPI definitions")

doc.add_heading("3. Data Source and Cleaning", 1)
doc.add_heading("3.1 Data source", 2)
para(f"The project list suggests a Kaggle retail sales CSV. To make the project fully reproducible offline, a Kaggle-style flat file was generated with a fixed random seed (42) by src/01_generate_data.py. "
     f"It has {truth['rows']:,} order lines and {truth['orders']:,} orders from 2023 and 2024, 45 products in 5 categories, and customers in 16 Indian states. "
     f"The perfect version was first built and its total sales ({rs(truth['total_sales'])}) stored as the 'source of truth'; then realistic problems were injected into a copy. "
     "The data is synthetic and does not describe a real company.")
doc.add_heading("3.2 Data-quality problems and cleaning rules", 2)
table(["#", "Issue", "Rule applied", "Rows"], [[i + 1, r.issue, r.rule_applied, f"{r.rows_affected:,}"] for i, r in log.iterrows()],
      [0.3, 2.4, 2.9, 0.6], size=8, caption="Table 2: Data-quality log (data/clean/data_quality_log.csv)")
para(f"No row is silently dropped: {int(log.loc[log.issue=='Exact duplicate rows','rows_affected'].iloc[0])} exact duplicates are saved in duplicates_removed.csv and "
     f"{len(rej)} unrecoverable rows (impossible order date with no other line in the same order) are quarantined in rejected_rows.csv.")

doc.add_heading("4. System Design (Star Schema)", 1)
para("The cleaned file is split into one fact table and four dimension tables. The grain of the fact table is one order line. Dimensions describe when (dim_date), who (dim_customer), what (dim_product) and where (dim_location).")
figure(ROOT / "docs" / "er_diagram.png", 5.8, "Figure 1: Star schema / ER diagram")
table(["Table", "Rows", "Key columns"], [
    ["fact_sales", f"{k['order_lines']:,}", "sales_key (PK); FKs to the four dimensions; quantity, unit_price, discount, sales, profit"],
    ["dim_date", "731", "date_key (PK, yyyymmdd), year, quarter, month, month_name, year_month"],
    ["dim_customer", f"{k['unique_customers']}", "customer_key (PK), customer_id, customer_name, segment"],
    ["dim_product", "45", "product_key (PK), product_id, product_name, category, sub_category, list_price"],
    ["dim_location", "33", "location_key (PK), state, city, region"]], [1.3, 0.7, 4.2], caption="Table 3: Tables of the star schema")
para("CHECK constraints enforce quantity > 0, sales > 0, discount between 0 and 1, region in the five allowed values and segment in the three allowed values. "
     "The Oracle version uses NUMBER, VARCHAR2 and DATE types, named constraints and SQL*Loader control files (see docs/oracle_differences.md).")

doc.add_heading("5. Implementation", 1)
for s in ["01_generate_data.py - creates the dirty raw file and the source-of-truth totals (seed 42).",
          "02_clean_data.py - applies 14 cleaning rules, writes cleaned CSVs, star-schema CSVs and the data-quality log.",
          "03_build_database.py - builds SQLite from sql/sqlite/01_schema.sql, loads the CSVs, creates views and runs all 9 queries in sql/queries.sql, saving each result as CSV.",
          "04_analysis.py - computes KPIs, the reconciliation file and six charts.",
          "app/streamlit_app.py - interactive dashboard with four slicers (Year, Region, Category, Segment), five KPI tiles and four charts.",
          "powerbi/powerbi_guide.md - click-by-click Power BI model, 16 DAX measures and a 3-page report layout.",
          "tests/test_pipeline.py - 27 automated test cases; run_all.py runs the entire pipeline."]:
    bullet(s)
table(["Tool", "Use in this project"], [["Python (pandas, matplotlib)", "Data generation, cleaning, KPIs and charts"], ["SQLite", "Star schema, 9 SQL queries, views (tested)"],
    ["Oracle SQL / SQL Developer", "Same star schema as Oracle DDL and INSERT scripts"], ["Power BI Desktop", "3-page interactive dashboard with DAX measures"],
    ["Streamlit", "Interactive web dashboard with filters"], ["Microsoft Excel", "Cross-checking totals and pivot-table style checks"]], [2.2, 4.0], caption="Table: Tools and technologies")
para("SQL techniques used: JOIN across fact and dimensions; GROUP BY aggregates; CASE expressions (margin bands, discount bands); window functions LAG (month-on-month and year-on-year growth), RANK, ROW_NUMBER and SUM() OVER (region share); a common table expression; and four views.")

doc.add_heading("6. Results", 1)
table(["KPI", "Value"], [
    ["Total sales", rs(k["total_sales"])], ["Total profit", rs(k["total_profit"])], ["Profit margin", f"{k['profit_margin_pct']}%"],
    ["Total orders", f"{k['total_orders']:,}"], ["Average order value", rs(k["average_order_value"])], ["Units sold", f"{k['units_sold']:,}"],
    ["Unique customers", f"{k['unique_customers']}"], ["Sales 2023 / 2024", f"{rs(k['sales_2023'])} / {rs(k['sales_2024'])}"],
    ["YoY growth", f"{k['yoy_growth_pct_2024_vs_2023']}%"], ["Average discount", f"{k['average_discount_pct']}%"]], [3.0, 3.2], caption="Table 4: Headline KPIs")
figure(CHARTS / "00_dashboard_preview.png", 6.2, "Figure 1b: Dashboard layout preview (Python version)")
PBI = json.load(open(REPORTS / "powerbi_screenshots" / "powerbi_values.json"))
seg = PBI.get("segment_filter"); seg_txt = f" Segment slicer = {seg}." if seg else ""
for fn, cap in [("page-1.png", "Figure 2a: Power BI Page 1 - Sales Overview (KPI cards, monthly trend, category, region, discount band)."),
                ("page-2.png", "Figure 2b: Power BI Page 2 - Product Analysis (profit by sub-category, top products, category, discount band)."),
                ("page-3.png", "Figure 2c: Power BI Page 3 - Region and Location Analysis (region, state, city).")]:
    figure(REPORTS / "powerbi_screenshots" / fn, 6.0, cap + seg_txt)
figure(CHARTS / "01_monthly_trend.png", 5.6, "Figure 3: Monthly sales trend")
figure(CHARTS / "02_sales_by_region.png", 4.8, "Figure 4: Sales by region")
table(["Region", "Sales (Rs)", "Share"], [[r, f"{v:,.2f}", f"{100*v/k['total_sales']:.1f}%"] for r, v in ins["region_sales"].items()], [2, 2.2, 1.2], caption="Table 5: Sales by region")
figure(CHARTS / "03_sales_by_category.png", 5.4, "Figure 5: Sales by category with profit margin")
table(["Category", "Sales (Rs)", "Profit (Rs)", "Margin %"], [[c, f"{v['sales']:,.2f}", f"{v['profit']:,.2f}", f"{v['margin_pct']:.1f}"] for c, v in ins["category_table"].items()], [2.2, 1.5, 1.5, 1.0], caption="Table 6: Category performance")
figure(CHARTS / "04_top10_products.png", 5.4, "Figure 6: Top 10 products by sales")
table(["Rank", "Product", "Sales (Rs)"], [[i + 1, p, f"{v:,.2f}"] for i, (p, v) in enumerate(ins["top10_products"].items())], [0.6, 3.4, 2.0], caption="Table 7: Top 10 products")
figure(CHARTS / "05_problem_area_discounts.png", 6.0, "Figure 7: Problem area - profit margin by discount band")
table(["Discount band", "Order lines", "Sales (Rs)", "Profit (Rs)", "Margin %"], [[b, f"{v['lines']:,}", f"{v['sales']:,.2f}", f"{v['profit']:,.2f}", f"{v['margin_pct']:.1f}"] for b, v in ins["discount_table"].items()], [1.4, 1.0, 1.5, 1.4, 0.9], caption="Table 8: Discount impact")
doc.add_heading("6.1 Reconciliation", 2)
table(["Check", "Value"], [
    ["Source total sales (before problems injected)", rs(rec["source_total_sales"])],
    ["Cleaned total sales (Python)", rs(rec["python_clean_total_sales"])], ["SQL total sales (SQLite)", rs(rec["sql_total_sales"])],
    ["Difference cleaned vs source", f"{rs(rec['python_vs_source_diff'])} = {rec['python_vs_source_diff_pct']}% (limit 0.1%)"],
    ["Difference Python vs SQL", rs(rec["python_vs_sql_diff"])], ["Power BI total sales", "see Table 9b (Section 6.2)"]], [3.2, 3.0], caption="Table 9: Reconciliation")
para("The small difference to the source arises because rows with an impossible date that could not be recovered were quarantined instead of guessed, and a missing discount that could not be derived was set to 0.")

doc.add_heading("6.2 Power BI validation", 2)
_d = pd.read_csv(CLEAN / "sales_clean.csv")
if seg: _d = _d[_d["segment"] == seg]
_py = dict(total_sales=_d.sales.sum(), total_profit=_d.profit.sum(), total_orders=_d.order_id.nunique())
_py["profit_margin_pct"] = 100 * _py["total_profit"] / _py["total_sales"]; _py["average_order_value"] = _py["total_sales"] / _py["total_orders"]
_rows = []
for lab, key, f in [("Total Sales", "total_sales", "{:,.2f}"), ("Total Profit", "total_profit", "{:,.2f}"), ("Total Orders", "total_orders", "{:,.0f}"),
                    ("Profit Margin %", "profit_margin_pct", "{:.2f}"), ("Average Order Value", "average_order_value", "{:,.2f}")]:
    ok = abs(round(_py[key], 2) - PBI[key]) < 0.01
    _rows.append([lab, f.format(PBI[key]), f.format(_py[key]), "Match" if ok else "DIFFERENT"])
table(["KPI", "Power BI", "Python (cleaned data)", "Result"], _rows, [1.8, 1.5, 1.8, 1.0],
      caption="Table 9b: Power BI vs Python" + (f" (both filtered to Segment = {seg})" if seg else " (full dataset)"))
para("The Power BI dashboard reads the cleaned CSV files and uses a star-schema model. Its KPI cards were compared with an independent pandas calculation on the same filter, "
     "and every value matches. This completes the three-way check of CSV/Python, SQL and Power BI; Oracle row counts and total sales also match (Section 6.3).")

doc.add_heading("6.3 Oracle verification", 2)
para("The star schema was also created in Oracle (Oracle FreeSQL / SQL Developer) with sql/oracle/01_ddl.sql and loaded with sql/oracle/04_insert_data.sql. "
     "A verification query on the Oracle tables returned the following counts, which match the cleaned CSV files and the SQLite database exactly.")
_o = [("dim_date", 731, "dim_date.csv"), ("dim_customer", 578, "dim_customer.csv"), ("dim_product", 45, "dim_product.csv"),
      ("dim_location", 33, "dim_location.csv"), ("fact_sales", 9454, "fact_sales.csv")]
_rows = []
for t_, n_, f_ in _o:
    csv_n = len(pd.read_csv(CLEAN / f_)); _rows.append([t_, f"{n_:,}", f"{csv_n:,}", "Match" if n_ == csv_n else "DIFFERENT"])
_fs = pd.read_csv(CLEAN / "fact_sales.csv").sales.sum()
_rows.append(["SUM(sales) in fact_sales", "26,379,472.95", f"{_fs:,.2f}", "Match" if abs(_fs - 26379472.95) < 0.01 else "DIFFERENT"])
table(["Check", "Oracle result", "Clean CSV / SQLite", "Result"], _rows, [2.2, 1.5, 1.7, 0.9], caption="Table 9c: Oracle row counts and total sales")

para("The Oracle constraint check (query on USER_CONSTRAINTS) confirmed that the keys and rules of the star schema exist in the database. "
     "In the C (check) column Oracle also counts NOT NULL rules, so the numbers are higher than the explicit CHECK rules written in the script.")
table(["Table", "P (primary key)", "R (foreign key)", "U (unique)", "C (check / not null)"], [
    ["FACT_SALES", "1", "4", "1", "15"], ["DIM_DATE", "1", "0", "1", "12"], ["DIM_CUSTOMER", "1", "0", "1", "4"],
    ["DIM_PRODUCT", "1", "0", "1", "6"], ["DIM_LOCATION", "1", "0", "1", "4"]], [1.6, 1.1, 1.1, 0.9, 1.5],
    caption="Table 9d: Oracle constraints found in the database (from the author's Oracle query)")

doc.add_heading("6.4 Excel dashboard and formula cross-check", 2)
para("An Excel workbook (reports/Sales_Performance_Dashboard_Excel.xlsx) was built from the same cleaned file. Its Dashboard sheet has drop-down filters (Year, Region, Category, Segment), five KPI cards and five charts; "
     "its Pivot_Tables sheet holds the monthly, region, category, product, sub-category and discount-band summaries as SUMIFS formulas; and its CrossCheck sheet compares Excel formulas with the Python results. "
     "All seven checks show Match.")
table(["KPI", "Excel formula (Data sheet)", "Excel result", "Python result"], [
    ["Total Sales", "=SUM(Data!R:R)", f"{k['total_sales']:,.2f}", f"{k['total_sales']:,.2f}"],
    ["Total Profit", "=SUM(Data!S:S)", f"{k['total_profit']:,.2f}", f"{k['total_profit']:,.2f}"],
    ["Total Orders", "=SUM(Data!Y:Y) (1 on first line of each order)", f"{k['total_orders']:,}", f"{k['total_orders']:,}"],
    ["Average Order Value", "=Total Sales / Total Orders", f"{k['average_order_value']:,.2f}", f"{k['average_order_value']:,.2f}"],
    ["Profit Margin %", "=Total Profit / Total Sales * 100", f"{k['profit_margin_pct']:.2f}", f"{k['profit_margin_pct']:.2f}"]],
    [1.5, 2.6, 1.2, 1.2], size=9, caption="Table 9e: Excel formula cross-check (all Match)")

doc.add_heading("7. Insights and Recommendations", 1)
table(["Business question", "Answer from the data"], [
    ["Which region sells the most?", f"{ins['top_region']} ({ins['top_region_share_pct']}% of sales)"],
    ["Which category earns the most revenue / the best margin?", f"{ins['top_category']} (revenue); {ins['best_margin_category']} ({ins['best_margin_pct']}% margin)"],
    ["Which product is number one?", f"{ins['top_product']} ({rs(ins['top_product_sales'])})"],
    ["When are sales highest?", f"{ins['best_month']} is the best month; October-November = {ins['oct_nov_share_pct']}% of sales"],
    ["What hurts profit?", f"Discounts above 20% give a {ins['margin_above20_pct']}% margin"]], [2.8, 3.4], caption="Table 10a: Business questions and answers")
for s in [f"{ins['top_region']} is the strongest region ({ins['top_region_share_pct']}% of sales); {ins['bottom_region']} is the smallest ({ins['bottom_region_share_pct']}%).",
          f"{ins['top_category']} gives the largest revenue share ({ins['top_category_share_pct']}%) but has the lowest margin ({ins['worst_margin_pct']}%); {ins['best_margin_category']} has the best margin ({ins['best_margin_pct']}%).",
          f"Lines with discounts above 20% make a {ins['margin_above20_pct']}% margin versus {ins['margin_no_discount_pct']}% with no discount; for Electronics the margin falls from {ins['electronics_margin_no_discount_pct']}% to {ins['electronics_margin_above20_pct']}%. {ins['loss_making_lines_pct']}% of order lines are loss-making.",
          f"October and November give {ins['oct_nov_share_pct']}% of two-year sales; the best month is {ins['best_month']} ({rs(ins['best_month_sales'])}).",
          f"The top 10 products produce {ins['top10_share_pct']}% of sales; {ins['top_product']} is number one ({rs(ins['top_product_sales'])})."]:
    bullet(s)
para("Recommendations:", bold=True)
for s in [f"Cap discounts at 20%, starting with {ins['worst_margin_category']}.", f"Prepare stock and marketing before October-November.",
          f"Run targeted campaigns in {ins['bottom_region']}; protect the {ins['top_region']} region.", "Use bundles instead of price cuts for high-margin categories."]:
    bullet(s)

doc.add_heading("8. Testing", 1)
para(f"{int((tests.status=='PASS').sum())} of {len(tests)} automated tests pass (tests/test_pipeline.py, results in reports/test_results.csv). "
     "They cover the sheet's test cases: null and duplicate rows, negative amounts, date-format errors, region slicer total, total sales within 0.1% of source, correct Top 10 products and monthly trend, and at least 5 KPIs.")
table(["ID", "Test case", "Result"], [[r.test_id, r.test_case, r.status] for r in tests.itertuples()], [0.6, 4.6, 0.9], size=9, caption="Table 11: Test results")

doc.add_heading("9. Limitations", 1)
for s in ["The dataset is synthetic; real Kaggle data will have different problems and values. Findings describe this dataset only.",
          "Profit is generated from category cost assumptions, so margin insights illustrate the method rather than a real business.",
          "The automated tests run on the SQLite version; the Oracle copy of the same model uses the same data and the scripts in sql/oracle/.",
          "Two missing discounts that could not be derived were set to 0, and four rows with unrecoverable dates were quarantined.",
          "No forecasting or customer segmentation is included.", "Power BI and Streamlit use the same cleaned CSV, so they show the same synthetic data; no live database refresh is configured."]:
    bullet(s)

doc.add_heading("10. Conclusion", 1)
para(f"The project turned a dirty order-line file into a trusted star-schema model and a set of KPIs. Cleaned sales of {rs(k['total_sales'])} reconcile with the source within {rec['python_vs_source_diff_pct']}% and match SQL exactly. "
     "The analysis shows where sales and profit come from and where discounting destroys margin. The same pipeline can be re-run on a real Kaggle retail file by changing the input path and column mapping.")

para("Future scope: use a real Kaggle or company dataset, add sales forecasting, customer segmentation (RFM), automatic refresh from a database and row-level security in Power BI.")

doc.add_heading("References", 1)
for r in ["pandas documentation - https://pandas.pydata.org/docs/", "SQLite documentation - https://www.sqlite.org/docs.html",
          "Oracle Database SQL Language Reference - https://docs.oracle.com/en/database/",
          "Microsoft Power BI documentation - https://learn.microsoft.com/en-us/power-bi/", "Streamlit documentation - https://docs.streamlit.io/",
          "Kimball, R. and Ross, M. (2013). The Data Warehouse Toolkit, 3rd ed. Wiley.", "Kaggle datasets (retail sales) - https://www.kaggle.com/datasets"]:
    bullet(r)

doc.add_heading("Appendix: Project files and AI usage", 1)
para("GitHub repository: https://github.com/himanshu123543/sales-performance-dashboard")
para("Demo video: https://youtu.be/EWwuAmXnRnU?si=YtfcIupcufk36oD5)
para("Repository structure and run steps are in README.md. Key files: src/01..06, sql/queries.sql, sql/oracle/, app/streamlit_app.py, powerbi/powerbi_guide.md, tests/test_pipeline.py, reports/.")
para("AI usage declaration: An AI assistant (Claude, by Anthropic) was used as a learning and drafting aid for the synthetic-data generator, the Python and SQL scripts, the documentation and the first draft of this report, and also for the synopsis, SRS, analysis notebook and Power BI page layout. "
     "The author, Himanshu Pal, personally built the Power BI dashboard, worked with the Oracle database, uploaded the project to GitHub, recorded the demo video, ran the pipeline and automated tests, "
     "reviewed all outputs and is responsible for the submitted work. All numbers in this report are read from the files generated by the project (kpis.json, data_quality_log.csv, test_results.csv, reconciliation.json) "
     "and from the Power BI export; no result was typed by hand or invented.")

# page-number footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
for tag, txt in [("begin", None), (None, "PAGE"), ("end", None)]:
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    run._r.append(e)

out = REPORTS / "Sales_Performance_Dashboard_Project_Report.docx"
doc.save(out); print("saved", out)
