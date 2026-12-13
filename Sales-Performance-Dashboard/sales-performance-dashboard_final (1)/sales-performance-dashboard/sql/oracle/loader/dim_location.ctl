-- SQL*Loader control file for dim_location
-- Run:  sqlldr userid=USER/PASSWORD@XE control=dim_location.ctl log=dim_location.log skip=1
LOAD DATA
INFILE '../../../data/clean/dim_location.csv'
APPEND INTO TABLE dim_location
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  location_key, state, city, region
)
