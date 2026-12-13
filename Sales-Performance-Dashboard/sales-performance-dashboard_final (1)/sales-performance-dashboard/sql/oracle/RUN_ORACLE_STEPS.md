# Oracle XE / SQL Developer - run steps (simplest route, no SQL*Loader)

Status honesty: these scripts were syntax-checked with a parser and written from the SQLite version that
passed all tests, but they were NOT executed on a real Oracle server here. Your own run is the proof.

1. Install Oracle XE (or use your college Oracle login) + SQL Developer. Connect as your user.
2. Open `sql/oracle/01_ddl.sql` -> press F5 (Run Script). Creates 5 tables. Check: no red errors.
3. Open `sql/oracle/04_insert_data.sql` -> press F5. (10,841 inserts, takes about 1-3 minutes.) It ends with COMMIT.
4. Verify - run these and compare:
   | Query | Must be |
   |---|---|
   | SELECT COUNT(*) FROM dim_date | 731 |
   | SELECT COUNT(*) FROM dim_customer | 578 |
   | SELECT COUNT(*) FROM dim_product | 45 |
   | SELECT COUNT(*) FROM dim_location | 33 |
   | SELECT COUNT(*) FROM fact_sales | 9454 |
   | SELECT ROUND(SUM(sales),2) FROM fact_sales | 26379472.95 |
5. Run `sql/oracle/03_views.sql`, then `sql/queries.sql` (F5). Compare with `reports/sql_results/*.csv` (SQLite results).
6. Take 3 screenshots: table counts, total-sales check, one query result. Add to report appendix.

Alternative loader: `sqlldr` with the `.ctl` files in `loader/` (see 02_load_order.md).
Common errors: ORA-00955 (table exists) -> rerun 01_ddl.sql; ORA-02291 (parent key not found) -> you loaded fact before dimensions;
ORA-00904 -> typo in column name.
