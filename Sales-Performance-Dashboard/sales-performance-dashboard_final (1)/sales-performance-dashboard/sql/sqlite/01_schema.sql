-- Star schema for SQLite (this is the version the Python scripts actually run).
PRAGMA foreign_keys = ON;
DROP VIEW  IF EXISTS vw_sales_detail;
DROP VIEW  IF EXISTS vw_monthly_sales;
DROP VIEW  IF EXISTS vw_product_performance;
DROP VIEW  IF EXISTS vw_region_summary;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_location;

CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,                       -- yyyymmdd
    full_date    TEXT    NOT NULL UNIQUE,
    year         INTEGER NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    quarter      INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month        INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name   TEXT    NOT NULL,
    year_month   TEXT    NOT NULL,
    day_of_week  TEXT    NOT NULL,
    is_weekend   INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);
CREATE TABLE dim_customer (
    customer_key  INTEGER PRIMARY KEY,
    customer_id   TEXT NOT NULL UNIQUE,
    customer_name TEXT NOT NULL,
    segment       TEXT NOT NULL CHECK (segment IN ('Consumer', 'Corporate', 'Small Business'))
);
CREATE TABLE dim_product (
    product_key  INTEGER PRIMARY KEY,
    product_id   TEXT NOT NULL UNIQUE,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    sub_category TEXT NOT NULL,
    list_price   REAL NOT NULL CHECK (list_price > 0)
);
CREATE TABLE dim_location (
    location_key INTEGER PRIMARY KEY,
    state        TEXT NOT NULL,
    city         TEXT NOT NULL,
    region       TEXT NOT NULL CHECK (region IN ('Central', 'East', 'North', 'South', 'West')),
    UNIQUE (state, city)
);
CREATE TABLE fact_sales (
    sales_key      INTEGER PRIMARY KEY,
    order_line_id  TEXT    NOT NULL UNIQUE,
    order_id       TEXT    NOT NULL,
    order_date_key INTEGER NOT NULL REFERENCES dim_date (date_key),
    ship_date      TEXT,
    customer_key   INTEGER NOT NULL REFERENCES dim_customer (customer_key),
    product_key    INTEGER NOT NULL REFERENCES dim_product (product_key),
    location_key   INTEGER NOT NULL REFERENCES dim_location (location_key),
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    unit_price     REAL    NOT NULL CHECK (unit_price > 0),
    discount       REAL    NOT NULL CHECK (discount >= 0 AND discount <= 1),
    sales          REAL    NOT NULL CHECK (sales > 0),
    profit         REAL    NOT NULL
);
CREATE INDEX ix_fact_date     ON fact_sales (order_date_key);
CREATE INDEX ix_fact_product  ON fact_sales (product_key);
CREATE INDEX ix_fact_customer ON fact_sales (customer_key);
CREATE INDEX ix_fact_location ON fact_sales (location_key);
