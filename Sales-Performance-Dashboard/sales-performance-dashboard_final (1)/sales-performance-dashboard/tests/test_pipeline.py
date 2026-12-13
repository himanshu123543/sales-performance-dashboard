"""
Pipeline tests (plain Python - no pytest needed).  Run from project root:  python tests/test_pipeline.py
Prints PASS/FAIL per test case and saves reports/test_results.csv. Exit code 1 if any test fails.
Covers the project-sheet test cases: null/duplicate rows, negative amounts, date format errors, region slicer,
total sales within 0.1% of source, top-10 products and monthly trend, >=5 KPIs.
"""
import json
import sqlite3
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from config import *

results = []
def check(test_id, name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append({"test_id": test_id, "test_case": name, "status": status, "detail": detail})
    print(f"[{status}] {test_id} {name}  {detail}")

clean = pd.read_csv(CLEAN / "sales_clean.csv", parse_dates=["order_date"])
fact = pd.read_csv(CLEAN / "fact_sales.csv")
dims = {k: pd.read_csv(CLEAN / f"{k}.csv") for k in ["dim_date", "dim_customer", "dim_product", "dim_location"]}
raw = pd.read_csv(RAW / "sales_raw.csv", dtype=str, keep_default_na=False)
log = pd.read_csv(CLEAN / "data_quality_log.csv")
kpis = json.load(open(REPORTS / "kpis.json"))
truth = json.load(open(REF / "source_truth.json"))
con = sqlite3.connect(DB_PATH)

# ---- raw file really contains the problems we claim to fix (test data is meaningful)
check("T01", "Raw file has duplicate rows", raw.duplicated().sum() > 0, f"{raw.duplicated().sum()} duplicates in raw")
check("T02", "Raw file has missing values", (raw[["region", "customer_name", "sales"]].replace({"": None}).isna().sum().sum()) > 0)
check("T03", "Raw file has negative amounts", (pd.to_numeric(raw.sales, errors="coerce") < 0).sum() > 0)
check("T04", "Raw file has non-ISO / invalid dates", (~raw.order_date.str.fullmatch(r"\d{4}-\d{2}-\d{2}")).sum() > 0)

# ---- cleaned data quality
check("T05", "No duplicate order_line_id in fact", not fact.order_line_id.duplicated().any())
check("T06", "No fully duplicate rows in clean file", not clean.duplicated().any())
req = ["order_line_id", "order_id", "order_date", "customer_id", "customer_name", "region", "state", "product_id",
       "category", "quantity", "unit_price", "discount", "sales", "profit"]
check("T07", "No missing required fields", clean[req].isna().sum().sum() == 0)
check("T08", "Sales > 0 and quantity > 0 (no negative amounts)", (clean.sales > 0).all() and (clean.quantity > 0).all())
check("T09", "Discount between 0 and 1", clean.discount.between(0, 1).all())
check("T10", "Order dates inside 2023-01-01..2024-12-31", clean.order_date.between("2023-01-01", "2024-12-31").all())
sd = pd.to_datetime(clean.ship_date)
check("T11", "Ship date never before order date", (sd.isna() | (sd >= clean.order_date)).all())
check("T12", "Region values are the 5 allowed values", set(clean.region) <= set(REGIONS), str(sorted(set(clean.region))))
check("T13", "sales = unit_price*quantity*(1-discount) (tolerance 0.02)",
      ((clean.unit_price * clean.quantity * (1 - clean.discount) - clean.sales).abs() <= 0.02).all())

# ---- star schema integrity
check("T14", "Every fact row has a matching date dim", fact.order_date_key.isin(dims["dim_date"].date_key).all())
check("T15", "Every fact row has a matching customer dim", fact.customer_key.isin(dims["dim_customer"].customer_key).all())
check("T16", "Every fact row has a matching product dim", fact.product_key.isin(dims["dim_product"].product_key).all())
check("T17", "Every fact row has a matching location dim", fact.location_key.isin(dims["dim_location"].location_key).all())
check("T18", "SQLite foreign-key check finds no violations", len(con.execute("PRAGMA foreign_key_check").fetchall()) == 0)

# ---- reconciliation
py_total = round(clean.sales.sum(), 2)
sql_total = con.execute("SELECT ROUND(SUM(sales),2) FROM fact_sales").fetchone()[0]
check("T19", "Python total sales == SQL total sales", abs(py_total - sql_total) < 0.01, f"python {py_total:,.2f} | sql {sql_total:,.2f}")
check("T20", "Row count: clean file == fact table", len(clean) == con.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0])
dev = 100 * abs(py_total - truth["total_sales"]) / truth["total_sales"]
check("T21", "Total sales within 0.1% of source", dev <= 0.1, f"deviation {dev:.4f}%")
check("T22", "KPI file total equals clean total", abs(kpis["total_sales"] - py_total) < 0.01)

# ---- business outputs
py_top10 = clean.groupby("product_name").sales.sum().sort_values(ascending=False).head(10).index.tolist()
sql_top10 = pd.read_sql_query("""SELECT p.product_name FROM fact_sales f JOIN dim_product p ON f.product_key=p.product_key
                                 GROUP BY p.product_name ORDER BY SUM(f.sales) DESC LIMIT 10""", con).product_name.tolist()
check("T23", "Top 10 products identical in Python and SQL", py_top10 == sql_top10)
py_m = clean.groupby("year_month").sales.sum().round(2)
sql_m = pd.read_sql_query("SELECT year_month, ROUND(SUM(sales),2) s FROM vw_sales_detail GROUP BY year_month", con).set_index("year_month").s
check("T24", "Monthly trend identical in Python and SQL (24 months)", len(py_m) == 24 and ((py_m - sql_m).abs() < 0.01).all())
reg = clean.groupby("region").sales.sum().sum()
check("T25", "Region slicer: sum of regions == total", abs(reg - py_total) < 0.01)
check("T26", "At least 5 KPIs saved in kpis.json", len(kpis) >= 5, f"{len(kpis)} KPIs")
check("T27", "Data-quality log exists and no row silently lost",
      len(raw) - log.loc[log.issue == "Exact duplicate rows", "rows_affected"].iloc[0]
      - (len(pd.read_csv(CLEAN / "rejected_rows.csv")) if (CLEAN / "rejected_rows.csv").exists() else 0) == len(clean),
      "raw - duplicates - rejected = clean")
con.close()

out = pd.DataFrame(results)
out.to_csv(REPORTS / "test_results.csv", index=False)
n_pass = (out.status == "PASS").sum()
print(f"\n{n_pass}/{len(out)} tests passed -> reports/test_results.csv")
sys.exit(0 if n_pass == len(out) else 1)
