-- Oracle versions of the views (CREATE OR REPLACE; TO_CHAR for dates).
CREATE OR REPLACE VIEW vw_sales_detail AS
SELECT f.sales_key, f.order_line_id, f.order_id, d.full_date AS order_date, d.year, d.quarter, d.month,
       d.month_name, d.year_month, c.customer_id, c.customer_name, c.segment,
       p.product_id, p.product_name, p.category, p.sub_category,
       l.state, l.city, l.region, f.quantity, f.unit_price, f.discount, f.sales, f.profit
FROM fact_sales f
JOIN dim_date d     ON f.order_date_key = d.date_key
JOIN dim_customer c ON f.customer_key   = c.customer_key
JOIN dim_product p  ON f.product_key    = p.product_key
JOIN dim_location l ON f.location_key   = l.location_key;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT year_month, year, month, ROUND(SUM(sales), 2) AS total_sales, ROUND(SUM(profit), 2) AS total_profit,
       COUNT(DISTINCT order_id) AS orders
FROM vw_sales_detail GROUP BY year_month, year, month;

CREATE OR REPLACE VIEW vw_product_performance AS
SELECT product_id, product_name, category, SUM(quantity) AS units_sold, ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit, ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM vw_sales_detail GROUP BY product_id, product_name, category;

CREATE OR REPLACE VIEW vw_region_summary AS
SELECT region, state, ROUND(SUM(sales), 2) AS total_sales, ROUND(SUM(profit), 2) AS total_profit,
       COUNT(DISTINCT order_id) AS orders
FROM vw_sales_detail GROUP BY region, state;
