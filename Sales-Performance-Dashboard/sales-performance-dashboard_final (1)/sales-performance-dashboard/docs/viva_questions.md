# Viva preparation (questions with short answers)
1. **What is a star schema? Why not one flat table?** One central fact table (numbers) joined to small dimension tables (descriptions). It avoids repeating text, makes joins fast and fits Power BI relationships.
2. **What is the grain of your fact table?** One row per order line (one product in one order).
3. **Which data problems did you find?** Duplicates, missing region/customer name/sales/discount, negative sales and quantity, discount typed as percent, mixed date formats, impossible dates, inconsistent text, ship date before order date (see `data_quality_report.md`).
4. **Why did you recompute negative sales instead of deleting rows?** Deleting loses real revenue. Sales is a formula (price x quantity x (1 - discount)), so the correct value can be rebuilt.
5. **What rows did you reject and why?** Rows whose order date was impossible and could not be recovered from another line of the same order - guessing a date would be unsafe. They are in `rejected_rows.csv`.
6. **How did you prove totals are correct?** Reconciliation: cleaned total vs source total (within 0.1%), Python total = SQL total, and Power BI card must match.
7. **Explain LAG.** A window function that returns the previous row's value; used for month-on-month and year-on-year growth.
8. **Difference between WHERE and HAVING? GROUP BY and PARTITION BY?** WHERE filters rows before grouping, HAVING filters groups. GROUP BY collapses rows; PARTITION BY keeps rows and calculates inside a window.
9. **What changes for Oracle?** Data types (NUMBER, VARCHAR2, DATE), `CREATE OR REPLACE VIEW`, no `AS` before table alias, `FETCH FIRST n ROWS ONLY` instead of LIMIT, SQL*Loader for loading (see `docs/oracle_differences.md`).
10. **What is a surrogate key?** An artificial integer key (customer_key) used instead of business ids, so joins stay stable.
11. **What is the difference between a measure and a calculated column in DAX?** A measure is calculated at query time and responds to slicers; a calculated column is stored per row at refresh time.
12. **Why does discount above 20% hurt?** In this data those lines earn a negative margin (see insights summary for the exact number).
13. **Is your data real?** No - it is synthetic Kaggle-style data generated with a fixed seed (42) so the project is reproducible. Say this clearly.
14. **What would you do with more time?** Forecasting, customer segmentation (RFM), live refresh from a database, row-level security in Power BI.
15. **What does `run_all.py` do?** Runs generate -> clean -> database -> analysis -> tests -> docs -> report in order.
