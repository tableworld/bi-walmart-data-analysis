# Walmart BI Data Analysis (Snowflake + dbt + Python)

End-to-end Business Intelligence pipeline analyzing Walmart retail store and department sales across macroeconomic indicators, store types, store sizes, markdowns, and holiday periods.

## Architecture & Tech Stack
- **Data Warehouse:** Snowflake (`WALMART_DB.RAW` -> `WALMART_DB.DBT_DEV`)
- **Transformation & Modeling:** dbt Cloud / dbt Studio (Star Schema with SCD Type 1 dimensions and SCD Type 2 snapshot history)
- **Reporting & Visualization:** Python (Snowpark, pandas, Matplotlib, Seaborn)

## Data Model (`WALMART_DB.DBT_DEV`)
- *walmart_date_dim* *(SCD Type 1):* Date dimension tracking `Date_id`, `Store_Date`, `Isholiday`, and audit timestamps.
- *walmart_store_dim* *(SCD Type 1):* Store dimension tracking `Store_id`, `Dept_id`, `Store_type`, `Store_size`, and audit timestamps.
- *walmart_fact_snapshot* *(dbt Snapshot — SCD Type 2):* Captures historical changes (`dbt_valid_from`, `dbt_valid_to`) across weekly sales, fuel price, temperature, unemployment, CPI, and markdown metrics (`Markdown1` – `Markdown5`).
- *walmart_fact_table* *(SCD Type 2):* Reads from `walmart_fact_snapshot` and maps `dbt_valid_from` and `dbt_valid_to` to `vrsn_start_date` and `vrsn_end_date` alongside core fact columns (`Store_id`, `Dept_id`, `Date_id`, `Store_size`, `Store_weekly_sales`, `Fuel_price`, `Store_temperature`, `Unemployment`, `CPI`, `Markdown1` – `Markdown5`).

## Visual Reports (`walmart_analysis_reports.py`)

### 1. Weekly Sales by Store and Holiday
![Weekly Sales by Store and Holiday](charts/weekly_sales_by_store_and_holiday.png)

### 2. Weekly Sales by Temperature and Year
![Weekly Sales by Temperature and Year](charts/weekly_sales_by_temp_and_year.png)

### 3. Weekly Sales by Store Size
![Weekly Sales by Store Size](charts/weekly_sales_by_store_size.png)

### 4. Weekly Sales by Store Type and Month
![Weekly Sales by Store Type and Month](charts/weekly_sales_by_store_type_and_month.png)

### 5. Markdown Sales by Year and Store
![Markdown Sales by Year and Store](charts/markdown_sales_by_year_and_store.png)

### 6. Weekly Sales by Store Type
![Weekly Sales by Store Type](charts/sales_by_store_type.png)

### 7. Fuel Price by Year
![Fuel Price by Year](charts/fuel_price_by_year.png)

### 8. Weekly Sales by Year, Month, and Date
![Weekly Sales by Year, Month, and Date](charts/weekly_sales_trend.png)

### 9. Weekly Sales by CPI
![Weekly Sales by CPI](charts/weekly_sales_by_cpi.png)

### 10. Department-Wise Weekly Sales
![Department-Wise Weekly Sales](charts/department_wise_weekly_sales.png)

### 11. Top 10 Stores by Weekly Sales
![Top 10 Stores by Weekly Sales](charts/top_10_stores.png)

### 12. Correlation Heatmap
![Correlation Heatmap](charts/correlation_heatmap.png)
