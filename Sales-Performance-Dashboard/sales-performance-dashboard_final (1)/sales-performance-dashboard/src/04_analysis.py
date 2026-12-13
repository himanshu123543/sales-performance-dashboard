"""
Step 4 - KPIs, reconciliation and charts.
Reads data/clean/sales_clean.csv  ->  reports/kpis.json, reports/reconciliation.json,
reports/charts/*.png, reports/insights.json
ASSUMPTIONS (stated as comments):
  A1  Sales = unit_price x quantity x (1 - discount); amounts are in Indian Rupees (Rs).
  A2  'Orders' = distinct order_id; 'Customers' = distinct customer_id with at least one order.
  A3  YoY growth compares full-year 2024 with full-year 2023.
  A4  Profit comes from the source file (sales minus cost); negative profit is allowed (loss-making lines).
"""
import json
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from config import *

CHARTS.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(CLEAN / "sales_clean.csv", parse_dates=["order_date"])
truth = json.load(open(REF / "source_truth.json"))

lakh = lambda v: f"{v/1e5:,.1f}"
fmt_lakh = FuncFormatter(lambda v, _: f"{v/1e5:,.0f}")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "figure.dpi": 110})
BLUE, ORANGE, GREEN, RED, GREY = "#1F4E79", "#E67E22", "#2E8B57", "#C0392B", "#7F8C8D"

# ---------------- KPIs ----------------
tot_sales, tot_profit = df.sales.sum(), df.profit.sum()
orders = df.order_id.nunique()
by_year = df.groupby("year").sales.sum()
kpis = {
    "total_sales": round(tot_sales, 2),
    "total_profit": round(tot_profit, 2),
    "profit_margin_pct": round(100 * tot_profit / tot_sales, 2),
    "total_orders": int(orders),
    "order_lines": int(len(df)),
    "average_order_value": round(tot_sales / orders, 2),
    "units_sold": int(df.quantity.sum()),
    "unique_customers": int(df.customer_id.nunique()),
    "sales_2023": round(by_year.get(2023, 0), 2),
    "sales_2024": round(by_year.get(2024, 0), 2),
    "yoy_growth_pct_2024_vs_2023": round(100 * (by_year[2024] / by_year[2023] - 1), 2),
    "average_discount_pct": round(100 * df.discount.mean(), 2),
}
json.dump(kpis, open(REPORTS / "kpis.json", "w"), indent=2)

# ---------------- reconciliation (source vs python vs sql) ----------------
con = sqlite3.connect(DB_PATH)
sql_total = con.execute("SELECT ROUND(SUM(sales),2) FROM fact_sales").fetchone()[0]
con.close()
diff = tot_sales - truth["total_sales"]
recon = {
    "source_total_sales": truth["total_sales"], "python_clean_total_sales": round(tot_sales, 2),
    "sql_total_sales": sql_total,
    "python_vs_source_diff": round(diff, 2),
    "python_vs_source_diff_pct": round(100 * abs(diff) / truth["total_sales"], 4),
    "python_vs_sql_diff": round(tot_sales - sql_total, 2),
    "tolerance_pct": 0.1,
    "within_tolerance": bool(100 * abs(diff) / truth["total_sales"] <= 0.1),
}
json.dump(recon, open(REPORTS / "reconciliation.json", "w"), indent=2)

# ---------------- aggregates ----------------
monthly = df.groupby("year_month").sales.sum()
region = df.groupby("region").agg(sales=("sales", "sum"), profit=("profit", "sum")).sort_values("sales", ascending=False)
cat = df.groupby("category").agg(sales=("sales", "sum"), profit=("profit", "sum"))
cat["margin"] = 100 * cat.profit / cat.sales
cat = cat.sort_values("sales", ascending=False)
top10 = df.groupby("product_name").sales.sum().sort_values(ascending=False).head(10)
bins = [-0.001, 0, 0.10, 0.20, 1.0]
labels = ["No discount", "Up to 10%", "11% to 20%", "Above 20%"]
df["disc_band"] = pd.cut(df.discount, bins=bins, labels=labels)
disc = df.groupby("disc_band", observed=True).agg(sales=("sales", "sum"), profit=("profit", "sum"), lines=("sales", "size"))
disc["margin"] = 100 * disc.profit / disc.sales
elec = df[df.category == "Electronics"]
elec_d = elec.groupby("disc_band", observed=True).agg(sales=("sales", "sum"), profit=("profit", "sum"))
elec_d["margin"] = 100 * elec_d.profit / elec_d.sales

# ---------------- charts ----------------
def save(fig, name):
    fig.tight_layout(); fig.savefig(CHARTS / name, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.2))
ax.plot(monthly.index, monthly.values, marker="o", color=BLUE)
ax.set_xticks(range(0, len(monthly), 2)); ax.set_xticklabels(monthly.index[::2], rotation=45, ha="right")
ax.yaxis.set_major_formatter(fmt_lakh)
ax.set_title("Monthly Sales Trend (2023-2024)"); ax.set_xlabel("Month"); ax.set_ylabel("Sales (Rs lakh)")
ax.grid(axis="y", alpha=.3); save(fig, "01_monthly_trend.png")

fig, ax = plt.subplots(figsize=(7, 4))
b = ax.bar(region.index, region.sales, color=BLUE)
for r, v in zip(b, region.sales): ax.text(r.get_x() + r.get_width()/2, v, f"{100*v/tot_sales:.1f}%", ha="center", va="bottom", fontsize=9)
ax.yaxis.set_major_formatter(fmt_lakh); ax.set_title("Sales by Region (label = share of total)")
ax.set_xlabel("Region"); ax.set_ylabel("Sales (Rs lakh)"); save(fig, "02_sales_by_region.png")

fig, ax = plt.subplots(figsize=(8, 4))
y = range(len(cat))
ax.barh(list(y), cat.sales, color=GREEN)
ax.set_yticks(list(y)); ax.set_yticklabels(cat.index); ax.invert_yaxis()
for i, (s, m) in enumerate(zip(cat.sales, cat.margin)): ax.text(s, i, f"  margin {m:.1f}%", va="center", fontsize=9)
ax.xaxis.set_major_formatter(fmt_lakh); ax.set_xlim(0, cat.sales.max() * 1.25)
ax.set_title("Sales by Category (label = profit margin)"); ax.set_xlabel("Sales (Rs lakh)"); ax.set_ylabel("Category")
save(fig, "03_sales_by_category.png")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(top10.index[::-1], top10.values[::-1], color=ORANGE)
ax.xaxis.set_major_formatter(fmt_lakh); ax.set_title("Top 10 Products by Sales")
ax.set_xlabel("Sales (Rs lakh)"); ax.set_ylabel("Product"); save(fig, "04_top10_products.png")

fig, axs = plt.subplots(1, 2, figsize=(10, 4))
axs[0].bar(disc.index.astype(str), disc.margin, color=[RED if m < 0 else GREEN for m in disc.margin])
axs[0].axhline(0, color="black", lw=.8); axs[0].set_title("Profit Margin by Discount Band (all products)")
axs[0].set_xlabel("Discount band"); axs[0].set_ylabel("Profit margin (%)"); axs[0].tick_params(axis="x", rotation=20)
axs[1].bar(elec_d.index.astype(str), elec_d.margin, color=[RED if m < 0 else GREEN for m in elec_d.margin])
axs[1].axhline(0, color="black", lw=.8); axs[1].set_title("Problem Area: Electronics Margin by Discount")
axs[1].set_xlabel("Discount band"); axs[1].set_ylabel("Profit margin (%)"); axs[1].tick_params(axis="x", rotation=20)
save(fig, "05_problem_area_discounts.png")

# dashboard-style preview (NOT the Power BI file - a Python preview of the same layout)
fig = plt.figure(figsize=(14, 8.5))
fig.suptitle("Sales Performance Dashboard - Python preview (Power BI layout reference)", fontsize=14, fontweight="bold")
tiles = [("Total Sales", f"Rs {tot_sales/1e5:,.1f} L"), ("Total Profit", f"Rs {tot_profit/1e5:,.1f} L"),
         ("Profit Margin", f"{kpis['profit_margin_pct']:.1f}%"), ("Orders", f"{orders:,}"),
         ("Avg Order Value", f"Rs {kpis['average_order_value']:,.0f}"), ("YoY Growth", f"{kpis['yoy_growth_pct_2024_vs_2023']:+.1f}%")]
for i, (t, v) in enumerate(tiles):
    ax = fig.add_axes([0.03 + i * 0.16, 0.84, 0.15, 0.08]); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#EAF1F8", transform=ax.transAxes))
    ax.text(.5, .68, t, ha="center", fontsize=9, color=GREY); ax.text(.5, .22, v, ha="center", fontsize=14, fontweight="bold", color=BLUE)
a1 = fig.add_axes([0.05, 0.46, 0.42, 0.30]); a1.plot(monthly.index, monthly.values, marker="o", ms=3, color=BLUE)
a1.set_xticks(range(0, len(monthly), 3)); a1.set_xticklabels(monthly.index[::3], rotation=45, ha="right", fontsize=7)
a1.yaxis.set_major_formatter(fmt_lakh); a1.set_title("Monthly sales (Rs lakh)", fontsize=10)
a2 = fig.add_axes([0.56, 0.46, 0.17, 0.30]); a2.bar(region.index, region.sales, color=BLUE); a2.yaxis.set_major_formatter(fmt_lakh)
a2.set_title("By region", fontsize=10); a2.tick_params(axis="x", labelsize=7, rotation=30)
a3 = fig.add_axes([0.80, 0.46, 0.17, 0.30]); a3.barh(cat.index, cat.sales, color=GREEN); a3.invert_yaxis(); a3.xaxis.set_major_formatter(fmt_lakh)
a3.set_title("By category", fontsize=10); a3.tick_params(axis="y", labelsize=6)
a4 = fig.add_axes([0.20, 0.07, 0.27, 0.30]); a4.barh(top10.index[::-1], top10.values[::-1], color=ORANGE); a4.xaxis.set_major_formatter(fmt_lakh)
a4.set_title("Top 10 products", fontsize=10); a4.tick_params(axis="y", labelsize=7)
a5 = fig.add_axes([0.62, 0.07, 0.33, 0.30]); a5.bar(disc.index.astype(str), disc.margin, color=[RED if m < 0 else GREEN for m in disc.margin])
a5.axhline(0, color="black", lw=.8); a5.set_title("Margin % by discount band", fontsize=10); a5.tick_params(axis="x", labelsize=8)
fig.savefig(CHARTS / "00_dashboard_preview.png", bbox_inches="tight"); plt.close(fig)

# ---------------- insights (all numbers computed, nothing typed by hand) ----------------
best_m = monthly.idxmax(); worst_m = monthly.idxmin()
festive = df[df.month.isin([10, 11])].sales.sum() / tot_sales * 100
cat_yoy = (df.pivot_table(index="category", columns="year", values="sales", aggfunc="sum")
             .assign(g=lambda t: 100 * (t[2024] / t[2023] - 1)).g.round(1).to_dict())
ins = {
    "top_region": region.index[0], "top_region_share_pct": round(100 * region.sales.iloc[0] / tot_sales, 1),
    "bottom_region": region.index[-1], "bottom_region_share_pct": round(100 * region.sales.iloc[-1] / tot_sales, 1),
    "top_category": cat.index[0], "top_category_sales": round(cat.sales.iloc[0], 2),
    "top_category_share_pct": round(100 * cat.sales.iloc[0] / tot_sales, 1),
    "best_margin_category": cat.margin.idxmax(), "best_margin_pct": round(cat.margin.max(), 1),
    "worst_margin_category": cat.margin.idxmin(), "worst_margin_pct": round(cat.margin.min(), 1),
    "best_month": best_m, "best_month_sales": round(monthly.max(), 2),
    "weakest_month": worst_m, "weakest_month_sales": round(monthly.min(), 2),
    "oct_nov_share_pct": round(festive, 1),
    "top_product": top10.index[0], "top_product_sales": round(top10.iloc[0], 2),
    "top10_share_pct": round(100 * top10.sum() / tot_sales, 1),
    "margin_no_discount_pct": round(disc.margin.get("No discount"), 1),
    "margin_above20_pct": round(disc.margin.get("Above 20%"), 1),
    "electronics_margin_above20_pct": round(elec_d.margin.get("Above 20%"), 1),
    "electronics_margin_no_discount_pct": round(elec_d.margin.get("No discount"), 1),
    "lines_above20_pct": round(100 * disc.lines.get("Above 20%") / len(df), 1),
    "loss_making_lines_pct": round(100 * (df.profit < 0).mean(), 1),
    "category_yoy_pct": cat_yoy,
    "top10_products": {k: round(v, 2) for k, v in top10.items()},
    "region_sales": {k: round(v, 2) for k, v in region.sales.items()},
    "category_table": {k: {"sales": round(r.sales, 2), "profit": round(r.profit, 2), "margin_pct": round(r.margin, 2)} for k, r in cat.iterrows()},
    "discount_table": {str(k): {"lines": int(r.lines), "sales": round(r.sales, 2), "profit": round(r.profit, 2), "margin_pct": round(r.margin, 2)} for k, r in disc.iterrows()},
}
json.dump(ins, open(REPORTS / "insights.json", "w"), indent=2)

print(json.dumps(kpis, indent=2)); print(json.dumps(recon, indent=2))
print({k: v for k, v in ins.items() if not isinstance(v, dict)})
