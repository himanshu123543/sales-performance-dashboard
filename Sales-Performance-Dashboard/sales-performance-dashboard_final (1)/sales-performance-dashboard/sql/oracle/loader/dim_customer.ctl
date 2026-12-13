-- SQL*Loader control file for dim_customer
-- Run:  sqlldr userid=USER/PASSWORD@XE control=dim_customer.ctl log=dim_customer.log skip=1
LOAD DATA
INFILE '../../../data/clean/dim_customer.csv'
APPEND INTO TABLE dim_customer
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  customer_key, customer_id, customer_name, segment
)
