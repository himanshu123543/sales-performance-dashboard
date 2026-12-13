-- SQL*Loader control file for dim_date
-- Run:  sqlldr userid=USER/PASSWORD@XE control=dim_date.ctl log=dim_date.log skip=1
LOAD DATA
INFILE '../../../data/clean/dim_date.csv'
APPEND INTO TABLE dim_date
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  date_key, full_date DATE 'YYYY-MM-DD', year, quarter, month, month_name, year_month, day_of_week, is_weekend
)
