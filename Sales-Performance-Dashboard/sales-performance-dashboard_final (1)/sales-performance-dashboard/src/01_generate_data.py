"""
Step 1 - Generate a realistic RAW retail sales dataset (fixed seed = 42).

WHY SYNTHETIC? The project sheet suggests a Kaggle retail sales CSV. This script builds a
Kaggle-style flat file (one row per order line) so the whole project runs offline. If you
download a real Kaggle file, put it in data/raw/ and map its columns in 02_clean_data.py.

The script first builds a PERFECT dataset (the "source of truth"), stores its total sales in
data/reference/source_truth.json, then INJECTS data-quality problems into a copy:
  duplicates, missing values, negative amounts, date-format errors, impossible dates,
  inconsistent text, discount entered as percent, ship date before order date.
"""
import json
import numpy as np
import pandas as pd
from config import *

SEED = 42
rng = np.random.default_rng(SEED)

# ---------- master data ----------
prod_rows = []
pid = 1
for cat, subs in PRODUCTS.items():
    for sub, items in subs.items():
        for name, price in items:
            prod_rows.append(dict(product_id=f"P{pid:03d}", product_name=name, category=cat,
                                  sub_category=sub, unit_price=float(price)))
            pid += 1
prod = pd.DataFrame(prod_rows)
pw = 1.0 / np.arange(1, len(prod) + 1) ** 0.6          # some products sell much more than others
rng.shuffle(pw)
prod["weight"] = pw / pw.sum()

first = ["Aarav", "Vivaan", "Aditya", "Rohan", "Karan", "Arjun", "Rahul", "Amit", "Neha", "Priya", "Sneha",
         "Pooja", "Anjali", "Kavya", "Riya", "Simran", "Rajesh", "Suresh", "Manish", "Deepak", "Isha",
         "Meera", "Nikhil", "Varun", "Tanvi", "Ritu", "Sanjay", "Vikas", "Divya", "Ankit"]
last = ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Nair", "Iyer", "Das", "Mehta",
        "Joshi", "Yadav", "Mishra", "Khan", "Jain", "Agarwal", "Chopra", "Bose", "Rao"]
N_CUST = 600
states = list(GEOGRAPHY)
cust = pd.DataFrame({
    "customer_id": [f"CUST{i:04d}" for i in range(1, N_CUST + 1)],
    "customer_name": [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(N_CUST)],
    "segment": rng.choice(SEGMENTS, N_CUST, p=[0.60, 0.25, 0.15]),
    "state": rng.choice(states, N_CUST),
})
cust["city"] = [rng.choice(GEOGRAPHY[s][1]) for s in cust.state]
cust["region"] = cust.state.map(STATE_REGION)
cust["weight"] = rng.gamma(2.0, 1.0, N_CUST)
cust["weight"] /= cust["weight"].sum()

# ---------- orders ----------
days = pd.date_range("2023-01-01", "2024-12-31")
month_mult = {1: .9, 2: .85, 3: .95, 4: .95, 5: 1.0, 6: .9, 7: .9, 8: 1.0, 9: 1.05, 10: 1.35, 11: 1.45, 12: 1.2}
w = np.array([(1 + 0.35 * i / len(days)) * month_mult[d.month] * (1.1 if d.weekday() >= 5 else 1.0)
              for i, d in enumerate(days)])
N_ORDERS = 5400
order_dates = np.sort(rng.choice(days, N_ORDERS, p=w / w.sum()))
seq = {}
rows = []
line_no = 1
for od in order_dates:
    od = pd.Timestamp(od)
    seq[od.year] = seq.get(od.year, 0) + 1
    oid = f"ORD-{od.year}-{seq[od.year]:05d}"
    c = cust.iloc[rng.choice(N_CUST, p=cust.weight.values)]
    n_lines = rng.choice([1, 2, 3, 4], p=[0.50, 0.30, 0.15, 0.05])
    items = rng.choice(len(prod), n_lines, replace=False, p=prod.weight.values)
    ship = od + pd.Timedelta(days=int(rng.integers(2, 8)))
    for i in items:
        p = prod.iloc[i]
        qty = 1 if p.unit_price > 10000 else int(rng.choice([1, 2, 3, 4], p=[0.55, 0.25, 0.12, 0.08]))
        disc = float(rng.choice([0, .05, .10, .15, .20, .30], p=[.35, .20, .20, .12, .08, .05]))
        sales = round(p.unit_price * qty * (1 - disc), 2)
        cost = p.unit_price * (1 - CATEGORY_MARGIN[p.category]) * qty
        rows.append(dict(order_line_id=f"LN{line_no:06d}", order_id=oid, order_date=od, ship_date=ship,
                         customer_id=c.customer_id, customer_name=c.customer_name, segment=c.segment,
                         state=c.state, city=c.city, region=c.region, product_id=p.product_id,
                         product_name=p.product_name, category=p.category, sub_category=p.sub_category,
                         unit_price=p.unit_price, quantity=qty, discount=disc, sales=sales,
                         profit=round(sales - cost, 2)))
        line_no += 1
truth = pd.DataFrame(rows)

REF.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)
json.dump({"seed": SEED, "rows": int(len(truth)), "orders": int(truth.order_id.nunique()),
           "total_sales": round(float(truth.sales.sum()), 2),
           "total_profit": round(float(truth.profit.sum()), 2),
           "note": "Source-of-truth totals BEFORE data-quality problems were injected."},
          open(REF / "source_truth.json", "w"), indent=2)

# ---------- inject problems into a copy ----------
raw = truth.copy()
n = len(raw)

def pick(frac, pool=None):
    pool = np.arange(n) if pool is None else pool
    return rng.choice(pool, int(round(frac * n)), replace=False)

# date formats (all recoverable)
fmts = ["%Y-%m-%d", "%d-%m-%Y", "%d %b %Y", "%Y/%m/%d"]
fchoice = rng.choice(len(fmts), n, p=[0.90, 0.06, 0.02, 0.02])
raw["order_date"] = [d.strftime(fmts[f]) for d, f in zip(truth.order_date, fchoice)]
raw["ship_date"] = [d.strftime("%Y-%m-%d") for d in truth.ship_date]

# impossible dates: mostly on multi-line orders so the date can be recovered from sibling lines
multi = truth.groupby("order_id").order_line_id.transform("count") > 1
cand = truth.index[multi].to_numpy()
first_per_order = truth.loc[cand].drop_duplicates("order_id").index.to_numpy()
bad_dates = rng.choice(first_per_order, 20, replace=False)
bad_vals = ["2023-02-30", "2024-06-31", "31-04-2023", "2023-13-05", "2024-02-30"]
for k, i in enumerate(bad_dates):
    raw.loc[i, "order_date"] = bad_vals[k % len(bad_vals)]
single = truth.index[~multi].to_numpy()
for i in rng.choice(single, 4, replace=False):          # a few unrecoverable ones on purpose
    raw.loc[i, "order_date"] = "2023-02-30"

# ship date before order date
for i in pick(0.003):
    raw.loc[i, "ship_date"] = (truth.order_date[i] - pd.Timedelta(days=3)).strftime("%Y-%m-%d")

# missing values
for i in pick(0.015): raw.loc[i, "region"] = rng.choice(["", "N/A"])
for i in pick(0.010): raw.loc[i, "customer_name"] = ""
for i in pick(0.008): raw.loc[i, "sales"] = np.nan
for i in pick(0.005): raw.loc[i, "discount"] = np.nan

# negative amounts / invalid values
for i in pick(0.007):
    if pd.notna(raw.loc[i, "sales"]): raw.loc[i, "sales"] = -abs(float(raw.loc[i, "sales"]))
for i in pick(0.003): raw.loc[i, "quantity"] = -abs(int(truth.quantity[i]))
for i in pick(0.004):
    if pd.notna(raw.loc[i, "discount"]) and raw.loc[i, "discount"] > 0:
        raw.loc[i, "discount"] = round(raw.loc[i, "discount"] * 100, 0)     # 0.15 entered as 15

# inconsistent text
def vary(col, fn, frac):
    for i in pick(frac):
        v = raw.loc[i, col]
        if isinstance(v, str) and v: raw.loc[i, col] = fn(v)
vary("region", lambda v: rng.choice([v.lower(), v.upper(), f" {v} ", f"{v} Zone"]), 0.06)
vary("category", lambda v: rng.choice([v.lower(), v.upper(), f"{v} "]), 0.04)
vary("sub_category", lambda v: rng.choice([v.lower(), v.upper()]), 0.03)
vary("state", lambda v: rng.choice([v.lower(), v.upper(), f"{v} "]), 0.03)
vary("segment", lambda v: rng.choice([v.lower(), v.upper()]), 0.02)
vary("product_name", lambda v: f"{v}  ", 0.02)
odisha = raw.state == "Odisha"
raw.loc[odisha, "state"] = np.where(rng.random(odisha.sum()) < 0.1, "Orissa", "Odisha")

# exact duplicate rows (copy of already-corrupted rows)
dups = raw.iloc[rng.choice(n, int(0.018 * n), replace=False)]
raw = pd.concat([raw, dups], ignore_index=True)
raw = raw.iloc[rng.permutation(len(raw))].reset_index(drop=True)

raw.to_csv(RAW / "sales_raw.csv", index=False)
print(f"Perfect source rows: {len(truth):,} | RAW file rows (with problems): {len(raw):,}")
print(f"Source-of-truth total sales: Rs {truth.sales.sum():,.2f}")
print("Saved data/raw/sales_raw.csv and data/reference/source_truth.json")
