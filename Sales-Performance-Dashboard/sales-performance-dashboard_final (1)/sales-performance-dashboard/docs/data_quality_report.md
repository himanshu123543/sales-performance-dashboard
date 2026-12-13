# Data Quality Report

Raw file: **9,628 rows** -> cleaned file: **9,454 rows**. Nothing is dropped silently: 170 exact duplicates are saved in `data/clean/duplicates_removed.csv` and 4 unrecoverable row(s) in `data/clean/rejected_rows.csv`.

## Issues found and rules applied

| # | Issue | Rule applied | Rows affected |
|---|---|---|---|
| 1 | Rows read from raw file (information only) | No change - file read as text | 9,628 |
| 2 | Leading/trailing spaces in text fields | R1: strip() on every column | 550 |
| 3 | Missing region (detected in raw file, before duplicate removal) | R2: blank/'N/A' treated as missing; repaired later by R8/R10/R13/R14 | 145 |
| 4 | Missing customer name (detected in raw file, before duplicate removal) | R2: blank/'N/A' treated as missing; repaired later by R8/R10/R13/R14 | 96 |
| 5 | Missing sales amount (detected in raw file, before duplicate removal) | R2: blank/'N/A' treated as missing; repaired later by R8/R10/R13/R14 | 79 |
| 6 | Missing discount (detected in raw file, before duplicate removal) | R2: blank/'N/A' treated as missing; repaired later by R8/R10/R13/R14 | 48 |
| 7 | Exact duplicate rows | R3: keep first copy, removed copies saved to duplicates_removed.csv | 170 |
| 8 | Duplicate order_line_id with different values | R4: keep first, others to rejected_rows.csv | 0 |
| 9 | Non-numeric text in unit_price | Converted with to_numeric(errors='coerce') -> missing | 0 |
| 10 | Non-numeric text in quantity | Converted with to_numeric(errors='coerce') -> missing | 0 |
| 11 | Non-numeric text in discount | Converted with to_numeric(errors='coerce') -> missing | 0 |
| 12 | Non-numeric text in sales | Converted with to_numeric(errors='coerce') -> missing | 0 |
| 13 | Non-numeric text in profit | Converted with to_numeric(errors='coerce') -> missing | 0 |
| 14 | Inconsistent text (case, 'Zone' suffix, 'Orissa') | R5/R6: title-case, remove ' Zone', Orissa->Odisha | 1,292 |
| 15 | Discount entered as percent (e.g. 15 instead of 0.15) | R7: divide by 100 when value > 1 | 21 |
| 16 | Negative quantity | R9: absolute value (sign entry error) | 28 |
| 17 | Missing discount (after duplicate removal) | R8: derived from sales/(price*qty) when possible, else 0 (assumption) | 47 |
| 18 |   of which could not be derived (set to 0) | R8 fallback - assumption documented | 2 |
| 19 | Negative sales amount | R10: recomputed = unit_price x quantity x (1-discount) | 66 |
| 20 | Missing sales amount (recompute) | R10: recomputed = unit_price x quantity x (1-discount) | 76 |
| 21 | Order dates in non-ISO format (dd-mm-yyyy, dd Mon yyyy, yyyy/mm/dd) | R11: parsed with explicit format list -> yyyy-mm-dd | 949 |
| 22 | Impossible/unparseable order dates (e.g. 30-Feb) | R11: recovered from another line of the same order_id when possible | 24 |
| 23 |   of which recovered from same-order lines | R11 recovery | 20 |
| 24 |   of which NOT recoverable -> moved to rejected_rows.csv | R11: quarantined (not silently dropped) | 4 |
| 25 | Ship date earlier than order date | R12: ship_date set to missing (not used in sales KPIs) | 28 |
| 26 | Missing region (after duplicate removal) | R13: filled from state->region lookup built from valid rows | 142 |
| 27 | Missing customer name (after duplicate removal) | R14: filled from other rows of the same customer_id | 95 |
| 28 | Rows written to cleaned file | Final count after all rules | 9,454 |

## Reconciliation (acceptance criterion: within 0.1%)

| Check | Value |
|---|---|
| Source total sales (before problems were injected) | Rs 26,395,955 |
| Cleaned total sales (Python) | Rs 26,379,473 |
| SQL total sales (SQLite fact_sales) | Rs 26,379,473 |
| Difference cleaned vs source | Rs -16,482 (0.0624%) |
| Difference Python vs SQL | Rs 0 |
| Within 0.1% tolerance? | YES |

The small difference exists because rows with an impossible order date that could not be recovered were quarantined instead of guessed, and a missing discount that could not be derived was set to 0 (documented assumption).

## Power BI check

After loading the cleaned CSVs into Power BI, the card **Total Sales** must show the same value as above (Rs 26,379,473). Write the Power BI value in your report to complete the 3-way reconciliation (CSV = SQL = Power BI).