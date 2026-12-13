-- SQL*Loader control file for dim_product
-- Run:  sqlldr userid=USER/PASSWORD@XE control=dim_product.ctl log=dim_product.log skip=1
LOAD DATA
INFILE '../../../data/clean/dim_product.csv'
APPEND INTO TABLE dim_product
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  product_key, product_id, product_name, category, sub_category, list_price
)
