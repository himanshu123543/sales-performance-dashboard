-- 9 business queries. Written to run on BOTH SQLite and Oracle (no LIMIT, no ||, no AS on table aliases).
-- ORACLE DIFFERENCES: none needed in this file. (If you prefer Top-N syntax: replace the outer
-- "WHERE sales_rank <= 10" with "FETCH FIRST 10 ROWS ONLY" - Oracle 12c+.)
-- Each block starts with "-- QUERY n: name" so Python can split and save every result as CSV.

-- QUERY 1: monthly_trend_mom
-- Business question: How do sales move month by month? (JOIN, GROUP BY, window LAG)
SELECT d.year_month,
       ROUND(SUM(f.sales), 2) AS total_sales,
       ROUND(LAG(SUM(f.sales)) OVER (ORDER BY d.year_month), 2) AS prev_month_sales,
       ROUND(100.0 * (SUM(f.sales) - LAG(SUM(f.sales)) OVER (ORDER BY d.year_month))
             / NULLIF(LAG(SUM(f.sales)) OVER (ORDER BY d.year_month), 0), 2) AS mom_growth_pct
FROM fact_sales f
JOIN dim_date d ON f.order_date_key = d.date_key
GROUP BY d.year_month
ORDER BY d.year_month;

-- QUERY 2: top10_products
-- Business question: Which 10 products earn the most sales? (JOIN, GROUP BY, RANK window)
SELECT * FROM (
    SELECT p.product_name, p.category, SUM(f.quantity) AS units_sold,
           ROUND(SUM(f.sales), 2) AS total_sales,
           RANK() OVER (ORDER BY SUM(f.sales) DESC) AS sales_rank
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_name, p.category
) t
WHERE sales_rank <= 10
ORDER BY sales_rank;

-- QUERY 3: region_share
-- Business question: Which regions contribute the most, and what is each share? (window SUM OVER)
SELECT l.region,
       ROUND(SUM(f.sales), 2) AS total_sales,
       ROUND(SUM(f.profit), 2) AS total_profit,
       ROUND(100.0 * SUM(f.sales) / SUM(SUM(f.sales)) OVER (), 2) AS share_of_total_pct
FROM fact_sales f
JOIN dim_location l ON f.location_key = l.location_key
GROUP BY l.region
ORDER BY total_sales DESC;

-- QUERY 4: category_margin_band
-- Business question: Which categories are profitable? (CASE expression)
SELECT p.category,
       ROUND(SUM(f.sales), 2) AS total_sales,
       ROUND(SUM(f.profit), 2) AS total_profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.sales), 2) AS margin_pct,
       CASE WHEN 100.0 * SUM(f.profit) / SUM(f.sales) >= 30 THEN 'High margin'
            WHEN 100.0 * SUM(f.profit) / SUM(f.sales) >= 18 THEN 'Medium margin'
            ELSE 'Low margin' END AS margin_band
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.category
ORDER BY margin_pct DESC;

-- QUERY 5: category_yoy
-- Business question: Which categories grew from 2023 to 2024? (CTE + LAG partitioned by category)
WITH yearly AS (
    SELECT p.category, d.year, SUM(f.sales) AS sales_amt
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    JOIN dim_date d    ON f.order_date_key = d.date_key
    GROUP BY p.category, d.year
)
SELECT category, year, ROUND(sales_amt, 2) AS total_sales,
       ROUND(LAG(sales_amt) OVER (PARTITION BY category ORDER BY year), 2) AS prev_year_sales,
       ROUND(100.0 * (sales_amt - LAG(sales_amt) OVER (PARTITION BY category ORDER BY year))
             / NULLIF(LAG(sales_amt) OVER (PARTITION BY category ORDER BY year), 0), 2) AS yoy_growth_pct
FROM yearly
ORDER BY category, year;

-- QUERY 6: segment_aov
-- Business question: Which customer segment has the highest average order value?
SELECT c.segment,
       COUNT(DISTINCT f.order_id) AS orders,
       ROUND(SUM(f.sales), 2) AS total_sales,
       ROUND(SUM(f.sales) / COUNT(DISTINCT f.order_id), 2) AS avg_order_value
FROM fact_sales f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.segment
ORDER BY avg_order_value DESC;

-- QUERY 7: discount_band_impact
-- Business question: Do bigger discounts hurt profit? (CASE to build bands)
SELECT CASE WHEN f.discount = 0    THEN '1) No discount'
            WHEN f.discount <= 0.10 THEN '2) Up to 10%'
            WHEN f.discount <= 0.20 THEN '3) 11% to 20%'
            ELSE '4) Above 20%' END AS discount_band,
       COUNT(*) AS order_lines,
       ROUND(SUM(f.sales), 2) AS total_sales,
       ROUND(SUM(f.profit), 2) AS total_profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.sales), 2) AS margin_pct
FROM fact_sales f
GROUP BY CASE WHEN f.discount = 0    THEN '1) No discount'
              WHEN f.discount <= 0.10 THEN '2) Up to 10%'
              WHEN f.discount <= 0.20 THEN '3) 11% to 20%'
              ELSE '4) Above 20%' END
ORDER BY discount_band;

-- QUERY 8: top3_products_per_category
-- Business question: What are the best 3 products inside each category? (ROW_NUMBER, PARTITION BY)
SELECT * FROM (
    SELECT p.category, p.product_name, ROUND(SUM(f.sales), 2) AS total_sales,
           ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(f.sales) DESC) AS rank_in_category
    FROM fact_sales f
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY p.category, p.product_name
) t
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;

-- QUERY 9: reconciliation_total
-- Reconciliation: totals used to compare SQL vs Python vs Power BI.
SELECT COUNT(*) AS fact_rows, COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2) AS total_sales, ROUND(SUM(profit), 2) AS total_profit
FROM fact_sales;
