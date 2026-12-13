# Problem Statement, Objectives and KPI Definitions

## Problem statement (3 sentences)
A growing online retailer records every order line in one raw CSV file that contains duplicate rows, missing values, negative amounts and mixed date formats. Because of these errors, managers cannot trust total sales and cannot easily see which regions, categories and products create revenue and profit. This project cleans the data, models it as a star schema, answers business questions with SQL and shows the results in an interactive dashboard whose totals are reconciled across CSV, SQL and Power BI.

## Objectives (measurable)
1. Clean the raw file and log every fix with the number of rows affected (no silent deletion).
2. Keep total cleaned sales within **0.1%** of the source total, and Python total = SQL total.
3. Build a star schema (1 fact + 4 dimensions) with primary keys, foreign keys and CHECK constraints.
4. Deliver **at least 5 KPIs** and **3 slicers** (Year, Region, Category) with a correct **Top 10 products** list and **monthly trend**.
5. Pass all automated tests (duplicates, nulls, ranges, reconciliation, dimension matching).

## Business questions
1. How are sales and profit trending month by month and year on year?
2. Which regions and states contribute most to sales?
3. Which categories and products earn the most revenue and which earn the best margin?
4. Do discounts increase sales at the cost of profit?
5. Which customer segment has the highest average order value?

## KPI definitions
| KPI | Definition / formula | Unit |
|---|---|---|
| Total Sales | SUM(sales) where sales = unit_price x quantity x (1 - discount) | Rs |
| Total Profit | SUM(profit) | Rs |
| Profit Margin % | Total Profit / Total Sales x 100 | % |
| Total Orders | DISTINCT COUNT(order_id) | count |
| Average Order Value (AOV) | Total Sales / Total Orders | Rs |
| Units Sold | SUM(quantity) | units |
| Unique Customers | DISTINCT COUNT(customer_id) | count |
| YoY Growth % | (Sales 2024 - Sales 2023) / Sales 2023 x 100 | % |
| MoM Growth % | (Sales this month - Sales last month) / Sales last month x 100 | % |
| Average Discount % | AVERAGE(discount) x 100 | % |

## Scope
In: cleaning, star schema, SQL, KPIs, dashboards, tests, report. Out: forecasting/machine learning, live data feeds, user login.
