# Oracle load order (parents first, then the fact table)
1. `sqlplus USER/PASSWORD@XE @sql/oracle/01_ddl.sql`
2. From inside `sql/oracle/loader/`: run `sqlldr` for **dim_date, dim_customer, dim_product, dim_location**, then **fact_sales** (command is written at the top of every `.ctl` file).
   *No SQL*Loader? In SQL Developer: right-click table -> Import Data -> choose the CSV (tick "header").*
2b. Easier: run `04_insert_data.sql` in SQL Developer (see RUN_ORACLE_STEPS.md).
3. `@sql/queries.sql` (works on Oracle as-is) and `@sql/oracle/03_views.sql`.
4. Check: `SELECT COUNT(*), ROUND(SUM(sales),2) FROM fact_sales;` must match `reports/kpis.json` (rows and total sales).
