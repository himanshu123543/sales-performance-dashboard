# Software Requirements Specification: Sales Performance Dashboard

## 1. Introduction
The system cleans a raw sales CSV, stores it as a star schema, answers business questions and shows dashboards.

## 2. Overall description
- Users: sales manager, data analyst, project evaluator.
- Assumptions: Sales = unit price x quantity x (1 - discount) in Rs; underivable missing discount = 0.
- Constraints: Python 3.10+; Power BI Desktop is Windows only; synthetic batch data.

## 3. Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| FR1 | Generate raw CSV with fixed seed | High |
| FR2 | Remove duplicates and save removed rows | High |
| FR3 | Handle missing, negative and mixed-date values | High |
| FR4 | Quarantine unrecoverable rows | High |
| FR5 | Log rows affected per rule | High |
| FR6 | Load star schema with keys and constraints | High |
| FR7 | Run SQL queries and save results | High |
| FR8 | Save at least 5 KPIs | High |
| FR9 | Show trend, region, category, Top 10 views | High |
| FR10 | Filter by year, region, category, segment | High |
| FR11 | Run tests and save PASS/FAIL | High |
| FR12 | Provide Excel and Streamlit views | Medium |

## 4. Non-functional requirements
Time limits are targets, to be timed on the demo computer.

| ID | Requirement | Measurement |
|---|---|---|
| NFR1 | Accuracy | Within 0.1% of source; Python = SQL |
| NFR2 | Reproducibility | Two runs give same KPIs |
| NFR3 | Performance | Full run within 5 minutes |
| NFR4 | Responsiveness | Filter update within 3 seconds |
| NFR5 | Usability | Top region and category found within 1 minute |
| NFR6 | Traceability | Raw - duplicates - rejected = clean |
| NFR7 | Maintainability | One script per step, one command to run |

## 5. Data requirements
fact_sales with dim_date, dim_customer, dim_product, dim_location. Every fact row matches each dimension; sales and quantity > 0; discount 0 to 1; ship date not before order date.

## 6. Acceptance criteria
1. Pipeline runs without errors. 2. All tests pass. 3. No duplicate IDs or missing required fields. 4. Power BI totals match Python and SQL. 5. Filters work. 6. README explains how to run and says data is synthetic.
