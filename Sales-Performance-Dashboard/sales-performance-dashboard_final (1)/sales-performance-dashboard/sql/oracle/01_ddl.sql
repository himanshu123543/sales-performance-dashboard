-- Oracle 19c / 21c / XE DDL for the star schema.
-- NOT executed in this project's sandbox (no Oracle available) - run it in SQL Developer / SQL*Plus
-- and tell your teacher it was written from the tested SQLite version.
-- Differences from SQLite: NUMBER/VARCHAR2/DATE types, named constraints, no PRAGMA, DROP needs CASCADE CONSTRAINTS.

BEGIN
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN
            ('FACT_SALES','DIM_DATE','DIM_CUSTOMER','DIM_PRODUCT','DIM_LOCATION')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

CREATE TABLE dim_date (
    date_key     NUMBER(8)     CONSTRAINT pk_dim_date PRIMARY KEY,
    full_date    DATE          NOT NULL,
    year         NUMBER(4)     NOT NULL CONSTRAINT ck_dd_year    CHECK (year BETWEEN 2000 AND 2100),
    quarter      NUMBER(1)     NOT NULL CONSTRAINT ck_dd_quarter CHECK (quarter BETWEEN 1 AND 4),
    month        NUMBER(2)     NOT NULL CONSTRAINT ck_dd_month   CHECK (month BETWEEN 1 AND 12),
    month_name   VARCHAR2(3)   NOT NULL,
    year_month   VARCHAR2(7)   NOT NULL,
    day_of_week  VARCHAR2(3)   NOT NULL,
    is_weekend   NUMBER(1)     NOT NULL CONSTRAINT ck_dd_weekend CHECK (is_weekend IN (0, 1)),
    CONSTRAINT uq_dim_date_full UNIQUE (full_date)
);

CREATE TABLE dim_customer (
    customer_key  NUMBER(6)     CONSTRAINT pk_dim_customer PRIMARY KEY,
    customer_id   VARCHAR2(10)  NOT NULL CONSTRAINT uq_dim_cust_id UNIQUE,
    customer_name VARCHAR2(60)  NOT NULL,
    segment       VARCHAR2(20)  NOT NULL CONSTRAINT ck_dc_segment CHECK (segment IN ('Consumer','Corporate','Small Business'))
);

CREATE TABLE dim_product (
    product_key  NUMBER(4)      CONSTRAINT pk_dim_product PRIMARY KEY,
    product_id   VARCHAR2(6)    NOT NULL CONSTRAINT uq_dim_prod_id UNIQUE,
    product_name VARCHAR2(60)   NOT NULL,
    category     VARCHAR2(40)   NOT NULL,
    sub_category VARCHAR2(40)   NOT NULL,
    list_price   NUMBER(10,2)   NOT NULL CONSTRAINT ck_dp_price CHECK (list_price > 0)
);

CREATE TABLE dim_location (
    location_key NUMBER(4)      CONSTRAINT pk_dim_location PRIMARY KEY,
    state        VARCHAR2(40)   NOT NULL,
    city         VARCHAR2(40)   NOT NULL,
    region       VARCHAR2(10)   NOT NULL CONSTRAINT ck_dl_region CHECK (region IN ('Central','East','North','South','West')),
    CONSTRAINT uq_dim_loc UNIQUE (state, city)
);

CREATE TABLE fact_sales (
    sales_key      NUMBER(8)     CONSTRAINT pk_fact_sales PRIMARY KEY,
    order_line_id  VARCHAR2(10)  NOT NULL CONSTRAINT uq_fact_line UNIQUE,
    order_id       VARCHAR2(16)  NOT NULL,
    order_date_key NUMBER(8)     NOT NULL CONSTRAINT fk_fs_date     REFERENCES dim_date (date_key),
    ship_date      DATE,
    customer_key   NUMBER(6)     NOT NULL CONSTRAINT fk_fs_customer REFERENCES dim_customer (customer_key),
    product_key    NUMBER(4)     NOT NULL CONSTRAINT fk_fs_product  REFERENCES dim_product (product_key),
    location_key   NUMBER(4)     NOT NULL CONSTRAINT fk_fs_location REFERENCES dim_location (location_key),
    quantity       NUMBER(4)     NOT NULL CONSTRAINT ck_fs_qty      CHECK (quantity > 0),
    unit_price     NUMBER(10,2)  NOT NULL CONSTRAINT ck_fs_price    CHECK (unit_price > 0),
    discount       NUMBER(3,2)   NOT NULL CONSTRAINT ck_fs_disc     CHECK (discount BETWEEN 0 AND 1),
    sales          NUMBER(12,2)  NOT NULL CONSTRAINT ck_fs_sales    CHECK (sales > 0),
    profit         NUMBER(12,2)  NOT NULL
);

CREATE INDEX ix_fact_date     ON fact_sales (order_date_key);
CREATE INDEX ix_fact_product  ON fact_sales (product_key);
CREATE INDEX ix_fact_customer ON fact_sales (customer_key);
CREATE INDEX ix_fact_location ON fact_sales (location_key);
