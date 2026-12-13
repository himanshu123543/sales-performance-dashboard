# Draw the ER / star-schema diagram in draw.io (diagrams.net)
A ready picture is in `docs/er_diagram.png`. To redraw it yourself (viva-friendly):
1. Open https://app.diagrams.net -> Blank diagram -> Shapes panel -> enable **Entity Relation**.
2. Put **fact_sales** in the centre. Columns: PK sales_key, UK order_line_id, order_id, FK order_date_key, FK customer_key, FK product_key, FK location_key, ship_date, quantity, unit_price, discount, sales, profit.
3. Put four tables around it:
   - **dim_date** (top-left): PK date_key, full_date, year, quarter, month, month_name, year_month, day_of_week, is_weekend
   - **dim_customer** (top-right): PK customer_key, customer_id, customer_name, segment
   - **dim_product** (bottom-left): PK product_key, product_id, product_name, category, sub_category, list_price
   - **dim_location** (bottom-right): PK location_key, state, city, region
4. Draw four lines from the fact table to each dimension with crow's-foot notation: **dimension (1) -> fact (many)**.
5. Label each line with the FK column name. Export: File -> Export as -> PNG (tick "Border width 10").
