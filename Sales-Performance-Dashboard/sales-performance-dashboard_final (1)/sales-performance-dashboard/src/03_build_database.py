"""
Step 3 - Build the SQLite database from sql/sqlite/01_schema.sql, load the cleaned CSVs,
create the views, then run EVERY query in sql/queries.sql and save each result to
reports/sql_results/qN_name.csv.
(For Oracle use the scripts in sql/oracle/ - see docs/oracle_setup.md.)
"""
import re
import sqlite3
import pandas as pd
from config import *

SQL_RESULTS.mkdir(parents=True, exist_ok=True)
if DB_PATH.exists():
    DB_PATH.unlink()
con = sqlite3.connect(DB_PATH)
con.executescript((ROOT / "sql/sqlite/01_schema.sql").read_text())

for table in ["dim_date", "dim_customer", "dim_product", "dim_location", "fact_sales"]:   # parents before child
    df = pd.read_csv(CLEAN / f"{table}.csv")
    df.to_sql(table, con, if_exists="append", index=False)
    print(f"loaded {table:13s} {len(df):>6,} rows")
con.executescript((ROOT / "sql/sqlite/02_views.sql").read_text())
con.commit()

text = (ROOT / "sql/queries.sql").read_text()
blocks = re.split(r"^-- QUERY (\d+): (\w+)\s*$", text, flags=re.M)
for i in range(1, len(blocks), 3):
    num, name, body = blocks[i], blocks[i + 1], blocks[i + 2]
    sql = "\n".join(l for l in body.splitlines() if not l.strip().startswith("--")).strip()
    res = pd.read_sql_query(sql, con)
    out = SQL_RESULTS / f"q{num}_{name}.csv"
    res.to_csv(out, index=False)
    print(f"Q{num} {name:28s} -> {len(res):>3} rows -> {out.name}")
con.close()
