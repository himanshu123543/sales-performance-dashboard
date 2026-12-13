# Demo video script (target 4-5 minutes - record with OBS Studio, Xbox Game Bar or Zoom)
| Time | Show | Say |
|---|---|---|
| 0:00-0:30 | Title slide / README | Name, roll number, project title, problem in one sentence |
| 0:30-1:15 | `data/raw/sales_raw.csv` in Excel, then `data_quality_log.csv` | Show duplicates, blanks, negative sales, mixed dates; "my script fixed each rule and logged rows affected" |
| 1:15-2:00 | VS Code: run `python run_all.py`; show tests 27/27 PASS | Explain cleaning -> SQL -> KPIs -> tests |
| 2:00-2:40 | SQL: open `sql/queries.sql`, `reports/sql_results/q2_top10_products.csv` | Explain JOIN, GROUP BY, CASE, LAG window function |
| 2:40-4:00 | Power BI dashboard: click Year, Region, Category slicers; drill from Year to Month; show KPI cards | Read total sales, show it equals SQL and Python total |
| 4:00-4:40 | Insights summary | Tell 3 insights and 2 recommendations with numbers |
| 4:40-5:00 | GitHub repo page | "Everything is reproducible with run_all.py" |
