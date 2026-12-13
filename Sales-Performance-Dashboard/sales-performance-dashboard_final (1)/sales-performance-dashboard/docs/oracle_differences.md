# SQLite vs Oracle - what changes

| Topic | SQLite (tested here) | Oracle (written, not executed here) |
|---|---|---|
| Types | INTEGER, TEXT, REAL | NUMBER(p,s), VARCHAR2(n), DATE |
| Foreign keys | `PRAGMA foreign_keys = ON;` needed | Always enforced; named `CONSTRAINT fk_...` |
| Dropping tables | `DROP TABLE IF EXISTS x;` | PL/SQL block or `DROP TABLE x CASCADE CONSTRAINTS PURGE` |
| Dates | stored as text `YYYY-MM-DD` | real `DATE`; load with `DATE 'YYYY-MM-DD'` mask |
| Create view | `CREATE VIEW` (drop first) | `CREATE OR REPLACE VIEW` |
| Top-N | `LIMIT 10` | `FETCH FIRST 10 ROWS ONLY` (12c+) or `ROWNUM` |
| Table alias | `FROM fact_sales AS f` allowed | `AS` NOT allowed before table alias -> `FROM fact_sales f` (queries.sql already does this) |
| String join | `a || b` | same, but NULL handling differs (`NVL`) |
| Bulk load | pandas `to_sql` | SQL*Loader `.ctl` files or SQL Developer import |
| Window functions (LAG, RANK, ROW_NUMBER, SUM OVER) | supported (3.25+) | supported - identical syntax |
