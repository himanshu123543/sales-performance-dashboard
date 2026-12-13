"""
Step 2 - Clean data/raw/sales_raw.csv -> data/clean/*.csv  (+ data_quality_log.csv)

Rules (each one is counted and logged; NO row is dropped silently):
  R1  strip spaces                    R7  discount entered as percent (15 -> 0.15)
  R2  blank/'N/A' -> missing          R8  missing discount derived from sales, else 0
  R3  exact duplicate rows removed    R9  negative quantity -> absolute value
  R4  duplicate order_line_id kept 1  R10 negative / missing sales recomputed = price*qty*(1-disc)
  R5  text standardised (case/zone)   R11 multi-format dates parsed to ISO; impossible dates
  R6  state 'Orissa' -> 'Odisha'          recovered from sibling lines of the same order
  R12 ship date before order date -> set to missing (flagged)
  R13 missing region from state; R14 missing customer name from customer_id
Rows that cannot be repaired go to data/clean/rejected_rows.csv (never silently lost).
"""
import numpy as np
import pandas as pd
from config import *

CLEAN.mkdir(parents=True, exist_ok=True)
log = []
def add(issue, rule, n):
    log.append({"issue": issue, "rule_applied": rule, "rows_affected": int(n)})

raw = pd.read_csv(RAW / "sales_raw.csv", dtype=str, keep_default_na=False)
n_raw = len(raw)
df = raw.copy()
add("Rows read from raw file (information only)", "No change - file read as text", n_raw)

# R1 strip whitespace
changed = pd.Series(False, index=df.index)
for c in df.columns:
    s = df[c].str.strip()
    changed |= (s != df[c])
    df[c] = s
add("Leading/trailing spaces in text fields", "R1: strip() on every column", changed.sum())

# R2 blanks -> NaN
df = df.replace({"": np.nan, "N/A": np.nan, "NA": np.nan, "null": np.nan, "None": np.nan})
df["region"] = df["region"].replace(r"(?i)^(N/A|NA)\s+Zone$", np.nan, regex=True)   # 'N/A Zone' is also missing
for c, label in [("region", "Missing region"), ("customer_name", "Missing customer name"),
                 ("sales", "Missing sales amount"), ("discount", "Missing discount")]:
    add(label + " (detected in raw file, before duplicate removal)", "R2: blank/'N/A' treated as missing; repaired later by R8/R10/R13/R14", df[c].isna().sum())

# R3 exact duplicate rows
dup_mask = df.duplicated(keep="first")
df[dup_mask].to_csv(CLEAN / "duplicates_removed.csv", index=False)
add("Exact duplicate rows", "R3: keep first copy, removed copies saved to duplicates_removed.csv", dup_mask.sum())
df = df[~dup_mask].copy()

# R4 duplicate keys with different values
key_dup = df.duplicated("order_line_id", keep="first")
add("Duplicate order_line_id with different values", "R4: keep first, others to rejected_rows.csv", key_dup.sum())
rejected = [df[key_dup].assign(reject_reason="duplicate order_line_id")]
df = df[~key_dup].copy()

# numeric types
for c in ["unit_price", "quantity", "discount", "sales", "profit"]:
    bad = pd.to_numeric(df[c], errors="coerce").isna() & df[c].notna()
    add(f"Non-numeric text in {c}", "Converted with to_numeric(errors='coerce') -> missing", bad.sum())
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["quantity"] = df["quantity"].astype("Int64")

# R5 / R6 text standardisation
before = df[["region", "category", "sub_category", "state", "segment"]].copy()
df["region"] = (df["region"].str.lower().str.replace(r"\s*zone$", "", regex=True).str.strip().str.title())
for c in ["category", "sub_category", "state", "segment"]:
    df[c] = df[c].str.title()
df["state"] = df["state"].replace({"Orissa": "Odisha"})
txt_changed = ((before != df[["region", "category", "sub_category", "state", "segment"]]) & before.notna()).any(axis=1)
add("Inconsistent text (case, 'Zone' suffix, 'Orissa')", "R5/R6: title-case, remove ' Zone', Orissa->Odisha", txt_changed.sum())

# R7 discount as percent
pct = df["discount"] > 1
df.loc[pct, "discount"] = df.loc[pct, "discount"] / 100
add("Discount entered as percent (e.g. 15 instead of 0.15)", "R7: divide by 100 when value > 1", pct.sum())

# R9 negative quantity
negq = df["quantity"] < 0
df.loc[negq, "quantity"] = df.loc[negq, "quantity"].abs()
add("Negative quantity", "R9: absolute value (sign entry error)", negq.sum())

# R8 missing discount
miss_d = df["discount"].isna()
ok = miss_d & (df["sales"] > 0)
df.loc[ok, "discount"] = (1 - df.loc[ok, "sales"] / (df.loc[ok, "unit_price"] * df.loc[ok, "quantity"])).round(2).clip(0, 1)
still = df["discount"].isna()
df.loc[still, "discount"] = 0.0
add("Missing discount (after duplicate removal)", "R8: derived from sales/(price*qty) when possible, else 0 (assumption)", miss_d.sum())
add("  of which could not be derived (set to 0)", "R8 fallback - assumption documented", (miss_d & ~ok).sum())

# R10 negative / missing sales
neg_s = df["sales"] < 0
miss_s = df["sales"].isna()
fix = neg_s | miss_s
df.loc[fix, "sales"] = (df.loc[fix, "unit_price"] * df.loc[fix, "quantity"] * (1 - df.loc[fix, "discount"])).round(2)
add("Negative sales amount", "R10: recomputed = unit_price x quantity x (1-discount)", neg_s.sum())
add("Missing sales amount (recompute)", "R10: recomputed = unit_price x quantity x (1-discount)", miss_s.sum())

# R11 dates
def parse_dates(s):
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for f in ["%Y-%m-%d", "%d-%m-%Y", "%d %b %Y", "%Y/%m/%d"]:
        m = out.isna() & s.notna()
        out[m] = pd.to_datetime(s[m], format=f, errors="coerce")
    return out
iso = df["order_date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}").fillna(False)
df["order_date_p"] = parse_dates(df["order_date"])
non_iso = (~iso) & df["order_date_p"].notna()
add("Order dates in non-ISO format (dd-mm-yyyy, dd Mon yyyy, yyyy/mm/dd)", "R11: parsed with explicit format list -> yyyy-mm-dd", non_iso.sum())
bad_date = df["order_date_p"].isna()
add("Impossible/unparseable order dates (e.g. 30-Feb)", "R11: recovered from another line of the same order_id when possible", bad_date.sum())
sib = df.loc[~bad_date].groupby("order_id")["order_date_p"].first()
rec = bad_date & df["order_id"].isin(sib.index)
df.loc[rec, "order_date_p"] = df.loc[rec, "order_id"].map(sib)
add("  of which recovered from same-order lines", "R11 recovery", rec.sum())
unrec = df["order_date_p"].isna()
add("  of which NOT recoverable -> moved to rejected_rows.csv", "R11: quarantined (not silently dropped)", unrec.sum())
rejected.append(df[unrec].assign(reject_reason="unrecoverable order_date"))
df = df[~unrec].copy()
df["order_date"] = df["order_date_p"]
df.drop(columns="order_date_p", inplace=True)

# R12 ship date
df["ship_date"] = pd.to_datetime(df["ship_date"], format="%Y-%m-%d", errors="coerce")
early = df["ship_date"] < df["order_date"]
df.loc[early, "ship_date"] = pd.NaT
add("Ship date earlier than order date", "R12: ship_date set to missing (not used in sales KPIs)", early.sum())

# R13 region from state
st_map = df.dropna(subset=["region"]).groupby("state")["region"].agg(lambda s: s.mode().iat[0]).to_dict()
mr = df["region"].isna()
df.loc[mr, "region"] = df.loc[mr, "state"].map(st_map)
add("Missing region (after duplicate removal)", "R13: filled from state->region lookup built from valid rows", mr.sum())

# R14 customer name
nm_map = df.dropna(subset=["customer_name"]).groupby("customer_id")["customer_name"].agg(lambda s: s.mode().iat[0]).to_dict()
mn = df["customer_name"].isna()
df.loc[mn, "customer_name"] = df.loc[mn, "customer_id"].map(nm_map).fillna("Unknown")
add("Missing customer name (after duplicate removal)", "R14: filled from other rows of the same customer_id", mn.sum())

# final derived columns
df["year"] = df["order_date"].dt.year
df["quarter"] = df["order_date"].dt.quarter
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.strftime("%b")
df["year_month"] = df["order_date"].dt.strftime("%Y-%m")
df["quantity"] = df["quantity"].astype(int)
df = df.sort_values("order_line_id").reset_index(drop=True)
df.to_csv(CLEAN / "sales_clean.csv", index=False, date_format="%Y-%m-%d")

if rejected:
    pd.concat(rejected).to_csv(CLEAN / "rejected_rows.csv", index=False)

# ---------- star schema tables ----------
dates = pd.date_range("2023-01-01", "2024-12-31")
dim_date = pd.DataFrame({"date_key": dates.strftime("%Y%m%d").astype(int), "full_date": dates.strftime("%Y-%m-%d"),
                         "year": dates.year, "quarter": dates.quarter, "month": dates.month,
                         "month_name": dates.strftime("%b"), "year_month": dates.strftime("%Y-%m"),
                         "day_of_week": dates.strftime("%a"), "is_weekend": (dates.weekday >= 5).astype(int)})
dim_customer = (df.sort_values("order_line_id").drop_duplicates("customer_id")[["customer_id", "customer_name", "segment"]]
                .sort_values("customer_id").reset_index(drop=True))
dim_customer.insert(0, "customer_key", range(1, len(dim_customer) + 1))
dim_product = (df.drop_duplicates("product_id")[["product_id", "product_name", "category", "sub_category", "unit_price"]]
               .sort_values("product_id").rename(columns={"unit_price": "list_price"}).reset_index(drop=True))
dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))
dim_location = df.drop_duplicates(["state", "city"])[["state", "city", "region"]].sort_values(["state", "city"]).reset_index(drop=True)
dim_location.insert(0, "location_key", range(1, len(dim_location) + 1))

fact = (df.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id")
          .merge(dim_product[["product_key", "product_id"]], on="product_id")
          .merge(dim_location[["location_key", "state", "city"]], on=["state", "city"]))
fact["order_date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
fact = fact.sort_values("order_line_id").reset_index(drop=True)
fact.insert(0, "sales_key", range(1, len(fact) + 1))
fact = fact[["sales_key", "order_line_id", "order_id", "order_date_key", "ship_date", "customer_key", "product_key",
             "location_key", "quantity", "unit_price", "discount", "sales", "profit"]]
for name, t in [("dim_date", dim_date), ("dim_customer", dim_customer), ("dim_product", dim_product),
                ("dim_location", dim_location), ("fact_sales", fact)]:
    t.to_csv(CLEAN / f"{name}.csv", index=False, date_format="%Y-%m-%d")

add("Rows written to cleaned file", "Final count after all rules", len(df))
pd.DataFrame(log).to_csv(CLEAN / "data_quality_log.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
print(f"\nraw {n_raw:,} -> clean {len(df):,} | duplicates removed {dup_mask.sum()} | quarantined {unrec.sum() + key_dup.sum()}")
print(f"Clean total sales: Rs {df.sales.sum():,.2f}")
