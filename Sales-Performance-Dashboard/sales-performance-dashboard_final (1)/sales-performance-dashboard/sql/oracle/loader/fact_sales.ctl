-- SQL*Loader control file for fact_sales
-- Run:  sqlldr userid=USER/PASSWORD@XE control=fact_sales.ctl log=fact_sales.log skip=1
LOAD DATA
INFILE '../../../data/clean/fact_sales.csv'
APPEND INTO TABLE fact_sales
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  sales_key, order_line_id, order_id, order_date_key, ship_date DATE 'YYYY-MM-DD' NULLIF ship_date=BLANKS, customer_key, product_key, location_key, quantity, unit_price, discount, sales, profit
)
