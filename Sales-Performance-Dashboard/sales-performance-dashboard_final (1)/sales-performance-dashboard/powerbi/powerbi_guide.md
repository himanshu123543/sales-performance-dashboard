# Power BI Guide - build the .pbix in about 45-60 minutes
Power BI Desktop runs on **Windows only** (Mac/Linux: use `app/streamlit_app.py` instead and say so in your report).
The `.pbix` file cannot be created outside Power BI Desktop, so follow these steps. Every number below comes from the tested pipeline.

## Part A - Load data (click-by-click)
1. Open Power BI Desktop -> **Home -> Get data -> Text/CSV**.
2. Load these 5 files from `data/clean/` one by one (click **Load**, not Transform): `dim_date.csv`, `dim_customer.csv`, `dim_product.csv`, `dim_location.csv`, `fact_sales.csv`.
3. **Home -> Transform data**. Check data types: `dim_date[full_date]` = Date, `fact_sales[ship_date]` = Date, `fact_sales[sales]`, `[profit]`, `[unit_price]`, `[discount]` = Fixed decimal / Decimal number, all `*_key` = Whole number. **Close & Apply**.
   (Tip: use a Parameter `DataFolder` for the path so the file works on any PC.)

## Part B - Model (star schema)
1. Left bar -> **Model view**. Create relationships by dragging (all **Many-to-one, single direction, dimension -> fact**):
   - `dim_date[date_key]` -> `fact_sales[order_date_key]`
   - `dim_customer[customer_key]` -> `fact_sales[customer_key]`
   - `dim_product[product_key]` -> `fact_sales[product_key]`
   - `dim_location[location_key]` -> `fact_sales[location_key]`
2. Select table `dim_date` -> **Table tools -> Mark as date table** -> choose `full_date`.
3. In Data view select `dim_date[month_name]` -> **Column tools -> Sort by column -> month** (so Jan..Dec sort correctly).
4. Create hierarchies (right-click a field -> *Add to hierarchy*): **Date** = year > quarter > month_name; **Geography** = region > state > city; **Product** = category > sub_category > product_name.
5. New calculated column in `fact_sales`:
```DAX
Discount Band =
SWITCH(TRUE(),
    fact_sales[discount] = 0,   "1) No discount",
    fact_sales[discount] <= 0.1, "2) Up to 10%",
    fact_sales[discount] <= 0.2, "3) 11% to 20%",
    "4) Above 20%")
```

## Part C - DAX measures (Home -> New measure; put them in a table called `_Measures`)
```DAX
Total Sales        = SUM(fact_sales[sales])                                   -- sum of line revenue
Total Profit       = SUM(fact_sales[profit])                                  -- sum of line profit
Profit Margin %    = DIVIDE([Total Profit], [Total Sales])                    -- profit as share of sales
Total Orders       = DISTINCTCOUNT(fact_sales[order_id])                      -- unique orders
Avg Order Value    = DIVIDE([Total Sales], [Total Orders])                    -- sales per order
Units Sold         = SUM(fact_sales[quantity])                                -- items sold
Unique Customers   = DISTINCTCOUNT(fact_sales[customer_key])                  -- buying customers
Avg Discount %     = AVERAGE(fact_sales[discount])                            -- average discount given
Sales LY           = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(dim_date[full_date]))   -- same period last year
YoY Growth %       = DIVIDE([Total Sales] - [Sales LY], [Sales LY])           -- year-on-year growth
Sales Last Month   = CALCULATE([Total Sales], DATEADD(dim_date[full_date], -1, MONTH))    -- previous month
MoM Growth %       = DIVIDE([Total Sales] - [Sales Last Month], [Sales Last Month])       -- month-on-month growth
Sales Share %      = DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()))       -- share of current selection
Product Rank       = RANKX(ALLSELECTED(dim_product[product_name]), [Total Sales], , DESC, Dense)  -- 1 = best seller
Loss-making Lines  = CALCULATE(COUNTROWS(fact_sales), fact_sales[profit] < 0)  -- order lines with a loss
Fact Rows          = COUNTROWS(fact_sales)                                    -- used for reconciliation
```
Format: Total Sales/Profit/AOV -> Measure tools -> Currency (or `#,0`); margin and growth measures -> Percentage with 1 decimal.

## Part D - Report pages
**Page 1 - Overview.** 6 **Card** visuals (Total Sales, Total Profit, Profit Margin %, Total Orders, Avg Order Value, YoY Growth %) | **Line chart**: X = Date hierarchy, Y = Total Sales (use the drill-down arrows: Year -> Quarter -> Month) | **Clustered bar**: region vs Total Sales | **Bar chart**: category vs Total Sales | **3 slicers**: `dim_date[year]`, `dim_location[region]`, `dim_product[category]` (+ optional `dim_customer[segment]`).

**Page 2 - Region & Product.** **Matrix**: rows = Geography hierarchy, values = Total Sales, Total Profit, Profit Margin % | **Bar chart** Top 10 products: Y = `product_name`, X = Total Sales, Filters pane -> *Top N* = 10 by Total Sales | **Filled map or bubble map** by state (needs internet/Bing; otherwise keep the bar chart) | same slicers synced (View -> Sync slicers).
**Drill-through:** create page *Product Details* (add `product_name` to the Drill-through field well); show cards + monthly line for that product. Right-click any product on Page 2 -> Drill through -> Product Details.

**Page 3 - Discounts & Profit (problem area).** **Column chart**: X = `Discount Band`, Y = Profit Margin % (conditional formatting: negative = red) | **Clustered column**: category vs Profit Margin % | **Table**: product, Total Sales, Profit Margin %, Loss-making Lines | **Card**: Avg Discount %.

## Part E - Formatting tips
- Import `powerbi/theme.json` (View -> Themes -> Browse for themes). Max 5-6 colours; blue for sales, green = good, red = loss.
- Titles on every visual, axis titles on, font size >= 10, align and equal-size cards, no 3D, sort bars descending.
- Do not use more than 7 visuals per page. Turn on *Edit interactions* so slicers do not break cards.
- Save as `powerbi/Sales_Performance_Dashboard.pbix` and export 3-4 screenshots to `reports/powerbi_screenshots/`.

## Part F - Reconciliation (this is what your teacher checks)
Put cards for these measures on a hidden page *Checks*. They must show:
| Measure | Expected value |
|---|---|
| Total Sales | 26,379,472.95 |
| Total Profit | 5,583,646.65 |
| Total Orders | 5,396 |
| Fact Rows | 9,454 |

Region slicer test - click each region; Total Sales must be:
| Region | Total Sales (Rs) |
|---|---|
| South | 6,644,543.00 |
| North | 6,055,991.45 |
| West | 4,945,160.60 |
| East | 4,692,465.55 |
| Central | 4,041,312.35 |

Top 10 products (Page 2) must match this order and values:
| Rank | Product | Total Sales (Rs) |
|---|---|---|
| 1 | Fitness Band | 2,514,493.80 |
| 2 | Samsung Galaxy M Phone | 2,242,675.40 |
| 3 | Redmi Note Smartphone | 1,820,128.65 |
| 4 | Cricket Bat | 1,766,666.55 |
| 5 | Running Shoes | 1,415,058.75 |
| 6 | Smart Watch | 1,367,857.95 |
| 7 | Realme Narzo Phone | 1,324,598.10 |
| 8 | Pressure Cooker 5L | 1,291,984.65 |
| 9 | Air Fryer | 1,219,953.15 |
| 10 | Women Saree | 1,094,811.90 |

If every value matches, write in your report: *"Total sales match across CSV, SQL and Power BI (difference 0.00)."*
If something does not match, you did not load the same cleaned files - re-check Part A.
