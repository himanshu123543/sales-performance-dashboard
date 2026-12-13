"""Step 9 - Build the Excel dashboard workbook from the cleaned CSV.
Sheets: Dashboard (filters, KPI cards, charts) | Pivot_Tables (formula-based summary tables) | CrossCheck (Excel vs Python KPIs)
        | Data (9,454 clean rows + helper columns) | How_To_Excel (steps for Power Query / real PivotTables / slicers).
Every number on the dashboard is an Excel formula on the Data sheet. Python values on CrossCheck come from reports/kpis.json."""
import json
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from config import *

df = pd.read_csv(CLEAN / "sales_clean.csv", parse_dates=["order_date", "ship_date"])
k = json.load(open(REPORTS / "kpis.json"))
N = len(df); LAST = N + 1
F = "Arial"; NAVY = "1F4E79"
hfont = Font(name=F, bold=True, color="FFFFFF"); hfill = PatternFill("solid", fgColor=NAVY)
thin = Side(style="thin", color="BFBFBF"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
def head(ws, row, col, labels):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=t); c.font = hfont; c.fill = hfill; c.alignment = Alignment(horizontal="center", wrap_text=True); c.border = box

wb = Workbook()
dash = wb.active; dash.title = "Dashboard"
pv = wb.create_sheet("Pivot_Tables"); cc = wb.create_sheet("CrossCheck"); data = wb.create_sheet("Data"); how = wb.create_sheet("How_To_Excel")

# ---------------- Data sheet ----------------
cols = list(df.columns)  # A..X ; Y,Z,AA helpers
head(data, 1, 1, cols + ["first_line_of_order", "discount_band", "first_line_of_order_in_category"])
for r, row in enumerate(df.itertuples(index=False), start=2):
    for c, v in enumerate(row, start=1):
        if pd.isna(v): continue
        if cols[c - 1] in ("order_date", "ship_date"): v = v.to_pydatetime()
        data.cell(row=r, column=c, value=v)
    data.cell(row=r, column=25, value=f"=IF(B{r}<>B{r-1},1,0)" if r > 2 else "=1")
    data.cell(row=r, column=26, value=f'=IF(Q{r}=0,"1) No discount",IF(Q{r}<=0.1,"2) Up to 10%",IF(Q{r}<=0.2,"3) 11% to 20%","4) Above 20%")))')
    data.cell(row=r, column=27, value=f"=IF(COUNTIFS($B$2:B{r},B{r},$M$2:M{r},M{r})=1,1,0)")
    data.cell(row=r, column=3).number_format = "yyyy-mm-dd"; data.cell(row=r, column=4).number_format = "yyyy-mm-dd"
    for c in (15, 18, 19): data.cell(row=r, column=c).number_format = "#,##0.00"
data.freeze_panes = "A2"; data.auto_filter.ref = f"A1:AA{LAST}"
for i in range(1, 28): data.column_dimensions[L(i)].width = 16
data.column_dimensions["L"].width = 24; data.column_dimensions["M"].width = 22
for row in data.iter_rows(min_row=2, max_row=LAST):
    for c in row: c.font = Font(name=F, size=10)

def rng(col): return f"Data!${col}$2:${col}${LAST}"
S, P, YR = rng("R"), rng("S"), rng("T")

# ---------------- Dashboard filters ----------------
dash.sheet_view.showGridLines = False
dash["A1"] = "SALES PERFORMANCE DASHBOARD"; dash["A1"].font = Font(name=F, size=22, bold=True, color=NAVY)
dash["A2"] = "Himanshu Pal | Roll No. 2500320100564 | ABES Engineering College, Ghaziabad | Data: data/clean/sales_clean.csv (synthetic, seed 42)"
dash["A2"].font = Font(name=F, size=9, italic=True, color="595959")
for col, lab, opts in [("B", "Year", "All,2023,2024"), ("D", "Region", "All,Central,East,North,South,West"),
                       ("F", "Category", "All,Beauty & Personal Care,Electronics,Fashion,Home & Kitchen,Sports & Fitness"),
                       ("H", "Segment", "All,Consumer,Corporate,Small Business")]:
    dash[f"{col}4"] = lab + " (choose from list)"; dash[f"{col}4"].font = Font(name=F, size=9, bold=True)
    dash[f"{col}5"] = "All"; dash[f"{col}5"].fill = PatternFill("solid", fgColor="FFF2CC"); dash[f"{col}5"].font = Font(name=F, bold=True, color="0000FF")
    dash[f"{col}5"].border = box; dash[f"{col}5"].alignment = Alignment(horizontal="center")
    dv = DataValidation(type="list", formula1=f'"{opts}"', allow_blank=False); dash.add_data_validation(dv); dv.add(f"{col}5")
dash["J5"] = "Yellow cells = filters. Pick 'All' to clear."; dash["J5"].font = Font(name=F, size=9, italic=True)

# criteria helper cells on Pivot_Tables
pv["A1"] = "Filter criteria (read from Dashboard - do not edit)"; pv["A1"].font = Font(name=F, bold=True)
crit = [("Year from", '=IF(Dashboard!B5="All",0,Dashboard!B5)'), ("Year to", '=IF(Dashboard!B5="All",9999,Dashboard!B5)'),
        ("Region", '=IF(Dashboard!D5="All","*",Dashboard!D5)'), ("Category", '=IF(Dashboard!F5="All","*",Dashboard!F5)'),
        ("Segment", '=IF(Dashboard!H5="All","*",Dashboard!H5)')]
for i, (a, f) in enumerate(crit, start=2):
    pv[f"A{i}"] = a; pv[f"B{i}"] = f; pv[f"A{i}"].font = Font(name=F); pv[f"B{i}"].font = Font(name=F)
def flt(skip=()):
    parts = [f'{YR},">="&Pivot_Tables!$B$2', f'{YR},"<="&Pivot_Tables!$B$3']
    if "region" not in skip: parts.append(f'{rng("J")},Pivot_Tables!$B$4')
    if "cat" not in skip: parts.append(f'{rng("M")},Pivot_Tables!$B$5')
    if "seg" not in skip: parts.append(f'{rng("G")},Pivot_Tables!$B$6')
    return ",".join(parts)
def sumifs(col, extra=""): return f"SUMIFS({rng(col)},{extra + ',' if extra else ''}{flt()})"
def orders(extra=""):
    e = extra + "," if extra else ""
    return f'IF(Dashboard!F5="All",SUMIFS({rng("Y")},{e}{flt()}),SUMIFS({rng("AA")},{e}{flt()}))'

# ---------------- KPI cards ----------------
kp = [("Total Sales", "=" + sumifs("R"), '"Rs" #,##0.00'), ("Total Profit", "=" + sumifs("S"), '"Rs" #,##0.00'),
      ("Total Orders", "=" + orders(), "#,##0"), ("Profit Margin", "=IFERROR(C9/B9,0)", "0.00%"),
      ("Average Order Value", "=IFERROR(B9/D9,0)", '"Rs" #,##0.00')]
# cards occupy B..J pairs: B/C, D/E, F/G, H/I, J/K -> values in row 9 (first cell of each pair)
cards = ["B", "D", "F", "H", "J"]
for (lab, f, nf), col in zip(kp, cards):
    nxt = L(dash[f"{col}1"].column + 1)
    dash.merge_cells(f"{col}7:{nxt}7"); dash.merge_cells(f"{col}8:{nxt}9")
    dash[f"{col}7"] = lab; dash[f"{col}7"].font = Font(name=F, size=10, color="595959", bold=True); dash[f"{col}7"].alignment = Alignment(horizontal="center")
    dash[f"{col}8"] = f; dash[f"{col}8"].number_format = nf; dash[f"{col}8"].font = Font(name=F, size=16, bold=True, color=NAVY)
    dash[f"{col}8"].alignment = Alignment(horizontal="center", vertical="center")
    for r in (7, 8, 9):
        for c in (col, nxt): dash[f"{c}{r}"].fill = PatternFill("solid", fgColor="EAF1F8"); dash[f"{c}{r}"].border = box
# fix cross references: card values live in row 8 (B8 sales, D8 profit, F8 orders, H8 margin, J8 AOV)
dash["H8"] = "=IFERROR(D8/B8,0)"; dash["J8"] = "=IFERROR(B8/F8,0)"
for i in range(1, 13): dash.column_dimensions[L(i)].width = 15
dash.column_dimensions["A"].width = 3

# ---------------- Pivot-style tables ----------------
def table(r0, title, labels, key_col, skip, with_profit=True, margin=False, count=False):
    pv.cell(row=r0, column=1, value=title).font = Font(name=F, bold=True, size=12, color=NAVY)
    hdr = [labels[0], "Sales (Rs)"] + (["Profit (Rs)"] if with_profit else []) + (["Margin %"] if margin else []) + (["Order lines"] if count else [])
    head(pv, r0 + 1, 1, hdr)
    for i, name in enumerate(labels[1], start=r0 + 2):
        pv.cell(row=i, column=1, value=name).font = Font(name=F)
        ex = f"{rng(key_col)},$A{i}"
        flt_s = flt(skip)
        pv.cell(row=i, column=2, value=f"=SUMIFS({S},{ex},{flt_s})").number_format = "#,##0.00"
        c = 3
        if with_profit: pv.cell(row=i, column=c, value=f"=SUMIFS({P},{ex},{flt_s})").number_format = "#,##0.00"; c += 1
        if margin: pv.cell(row=i, column=c, value=f"=IFERROR(C{i}/B{i},0)").number_format = "0.0%"; c += 1
        if count: pv.cell(row=i, column=c, value=f"=COUNTIFS({ex},{flt_s})").number_format = "#,##0"
        for cc_ in range(1, len(hdr) + 1): pv.cell(row=i, column=cc_).border = box
    return r0 + 2, r0 + 1 + len(labels[1])

months = sorted(df.year_month.unique()); regions = ["Central", "East", "North", "South", "West"]
cats = df.groupby("category").sales.sum().sort_values(ascending=False).index.tolist()
top = df.groupby("product_name").sales.sum().sort_values(ascending=False).head(10).index.tolist()
subs = df.groupby("sub_category").profit.sum().sort_values(ascending=False).index.tolist()
bands = ["1) No discount", "2) Up to 10%", "3) 11% to 20%", "4) Above 20%"]
m0, m1 = table(9, "Monthly Sales Analysis", ("Year-Month", months), "X", ())
r0, r1 = table(m1 + 3, "Region-wise Sales", ("Region", regions), "J", ("region",), margin=True)
c0, c1 = table(r1 + 3, "Category-wise Sales", ("Category", cats), "M", ("cat",), margin=True)
p0, p1 = table(c1 + 3, "Product-wise Sales (Top 10 products by overall sales)", ("Product", top), "L", ())
s0, s1 = table(p1 + 3, "Sub-category Profit", ("Sub-category", subs), "N", ())
d0, d1 = table(s1 + 3, "Discount Analysis (profit by discount band)", ("Discount band", bands), "Z", (), margin=True, count=True)
pv.column_dimensions["A"].width = 30
for col in "BCDE": pv.column_dimensions[col].width = 18

# ---------------- charts on Dashboard ----------------
def style(ch, title, xt, yt, w, h):
    ch.title = title; ch.x_axis.title = xt; ch.y_axis.title = yt; ch.width, ch.height = w, h
    ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    if ch.legend is not None: ch.legend.overlay = False
    ch.title.overlay = False; ch.x_axis.title.overlay = False; ch.y_axis.title.overlay = False
def bar(title, xt, yt, a, b, anchor, horiz=False, ycol=2, w=15.5, h=7.5):
    ch = BarChart(); ch.type = "bar" if horiz else "col"
    ch.add_data(Reference(pv, min_col=ycol, min_row=a - 1, max_row=b), titles_from_data=True)
    ch.set_categories(Reference(pv, min_col=1, min_row=a, max_row=b)); style(ch, title, xt, yt, w, h); ch.legend = None
    dash.add_chart(ch, anchor)
lc = LineChart(); lc.add_data(Reference(pv, min_col=2, min_row=m0 - 1, max_row=m1), titles_from_data=True)
lc.set_categories(Reference(pv, min_col=1, min_row=m0, max_row=m1)); style(lc, "Monthly Sales Trend", "Month", "Sales (Rs)", 31.5, 7.5); lc.legend = None
dash.add_chart(lc, "B11")
bar("Region-wise Sales", "Region", "Sales (Rs)", r0, r1, "B27")
bar("Category-wise Sales", "Category", "Sales (Rs)", c0, c1, "H27")
bar("Top 10 Products by Sales", "Product", "Sales (Rs)", p0, p1, "B43", horiz=True)
bar("Profit by Discount Band", "Discount band", "Profit (Rs)", d0, d1, "H43", ycol=3)

# ---------------- CrossCheck ----------------
cc["A1"] = "Formula cross-check: Excel formulas on the Data sheet vs Python (reports/kpis.json)"; cc["A1"].font = Font(name=F, bold=True, size=13, color=NAVY)
head(cc, 3, 1, ["KPI", "Excel formula result", "Python value (kpis.json)", "Difference", "Status", "Excel formula used"])
rows = [("Total Sales (Rs)", f"=SUM({S})", k["total_sales"], "#,##0.00", "=SUM(Data!R:R)"),
        ("Total Profit (Rs)", f"=SUM({P})", k["total_profit"], "#,##0.00", "=SUM(Data!S:S)"),
        ("Total Orders", f"=SUM({rng('Y')})", k["total_orders"], "#,##0", "=SUM(Data!Y:Y)  (Y = 1 on the first line of each order)"),
        ("Average Order Value (Rs)", "=ROUND(B4/B6,2)", k["average_order_value"], "#,##0.00", "=Total Sales / Total Orders"),
        ("Profit Margin %", "=ROUND(B5/B4*100,2)", k["profit_margin_pct"], "0.00", "=Total Profit / Total Sales * 100"),
        ("Order lines", f"=COUNTA({rng('A')})", k["order_lines"], "#,##0", "=COUNTA(Data!A:A)-1"),
        ("Units sold", f"=SUM({rng('P')})", k["units_sold"], "#,##0", "=SUM(Data!P:P)")]
for i, (lab, f, pyv, nf, note) in enumerate(rows, start=4):
    cc[f"A{i}"] = lab; cc[f"B{i}"] = f; cc[f"C{i}"] = pyv; cc[f"C{i}"].font = Font(name=F, color="0000FF")
    cc[f"D{i}"] = f"=B{i}-C{i}"; cc[f"E{i}"] = f'=IF(ABS(D{i})<0.01,"Match","CHECK")'; cc[f"F{i}"] = "Formula: " + note.lstrip("=")
    for col in "BCD": cc[f"{col}{i}"].number_format = nf
    for col in "ABCDEF": cc[f"{col}{i}"].border = box
cc["A12"] = "Blue values are copied from reports/kpis.json (source: Python pipeline). The Excel column is a live formula on the Data sheet."; cc["A12"].font = Font(name=F, size=9, italic=True)
for col, w in zip("ABCDEF", (26, 22, 24, 14, 10, 55)): cc.column_dimensions[col].width = w

# ---------------- How-to sheet ----------------
steps = ["HOW TO BUILD THE REAL POWER QUERY + PIVOT TABLE + SLICER VERSION IN EXCEL (Excel 2016+)", "",
 "PART A - Power Query (data cleaning)",
 "1. Data > Get Data > From Text/CSV > choose data/raw/sales_raw.csv > Transform Data.",
 "2. Home > Remove Rows > Remove Duplicates (select all columns).",
 "3. Transform > Format > Trim and Capitalize Each Word on text columns; Replace Values: ' Zone' -> '' and Orissa -> Odisha.",
 "4. Replace Errors / blank values: Transform > Replace Values (null -> fix by rule from data_quality_log.csv); Replace Errors for number columns.",
 "5. Change type of order_date to Date (Using Locale if needed); rows that fail become errors - keep them in a separate query, do not delete silently.",
 "6. Validate amounts: filter sales <= 0 and recompute with a custom column = unit_price * quantity * (1 - discount).",
 "7. Close & Load.",
 "",
 "PART B - Pivot Tables (Insert > PivotTable from the Data sheet)",
 "Monthly: Rows = year_month, Values = Sum of sales. | Region: Rows = region. | Category: Rows = category. | Product: Rows = product_name, sort Descending, Top 10 filter.",
 "Profit: Values = Sum of profit by category. | Discount: Rows = discount_band (column Z), Values = Sum of profit.",
 "",
 "PART C - Dashboard with slicers",
 "1. Insert a PivotChart for each pivot. 2. PivotTable Analyze > Insert Slicer: region, category, segment, year.",
 "3. Slicer > Report Connections: tick every PivotTable so one slicer filters all of them. 4. Put charts and slicers on one sheet, hide gridlines.",
 "",
 "NOTE: This workbook's Dashboard sheet uses drop-down filters + SUMIFS formulas (works without macros). The steps above create the same result with real PivotTables."]
for i, t in enumerate(steps, start=1):
    how[f"A{i}"] = t; how[f"A{i}"].font = Font(name=F, bold=t.startswith(("HOW", "PART")), size=11)
how.column_dimensions["A"].width = 140

dash.sheet_properties.tabColor = NAVY
dash.page_setup.orientation = "landscape"; dash.page_setup.fitToWidth = 1; dash.page_setup.fitToHeight = 0; dash.sheet_properties.pageSetUpPr.fitToPage = True
out = REPORTS / "Sales_Performance_Dashboard_Excel.xlsx"
wb.save(out); print("saved", out)
