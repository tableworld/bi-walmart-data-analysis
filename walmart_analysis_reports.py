import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from snowflake.snowpark.context import get_active_session

os.makedirs("charts", exist_ok=True)
session = get_active_session()

query = """
SELECT
    f.Store_id,
    f.Dept_id,
    f.Date_id,
    d.Store_Date,
    d.Isholiday,
    s.Store_type,
    f.Store_size,
    f.Store_weekly_sales,
    f.Fuel_price,
    f.Store_temperature,
    f.Unemployment,
    f.CPI,
    COALESCE(f.Markdown1, 0) + COALESCE(f.Markdown2, 0) +
    COALESCE(f.Markdown3, 0) + COALESCE(f.Markdown4, 0) +
    COALESCE(f.Markdown5, 0) AS Total_Markdown
FROM WALMART_DB.DBT_DEV.WALMART_FACT_TABLE f
JOIN WALMART_DB.DBT_DEV.WALMART_DATE_DIM d
    ON f.Date_id = d.Date_id
JOIN WALMART_DB.DBT_DEV.WALMART_STORE_DIM s
    ON f.Store_id = s.Store_id AND f.Dept_id = s.Dept_id
WHERE f.vrsn_end_date IS NULL
"""

df = session.sql(query).to_pandas()
df.columns = [c.upper() for c in df.columns]

df["STORE_DATE"] = pd.to_datetime(df["STORE_DATE"])
df["YEAR"] = df["STORE_DATE"].dt.year
df["MONTH"] = df["STORE_DATE"].dt.month
df["ISHOLIDAY_STR"] = df["ISHOLIDAY"].astype(str)

for num_col in [
    "STORE_ID",
    "DEPT_ID",
    "STORE_SIZE",
    "STORE_WEEKLY_SALES",
    "FUEL_PRICE",
    "STORE_TEMPERATURE",
    "UNEMPLOYMENT",
    "CPI",
    "TOTAL_MARKDOWN",
]:
    if num_col in df.columns:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

sns.set_theme(style="whitegrid")

# 1. Weekly Sales by Store and Holiday
store_holiday = (
    df.dropna(subset=["STORE_ID", "STORE_WEEKLY_SALES"])
    .groupby(["STORE_ID", "ISHOLIDAY_STR"], as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
)
plt.figure(figsize=(16, 6))
sns.barplot(
    data=store_holiday,
    x="STORE_ID",
    y="STORE_WEEKLY_SALES",
    hue="ISHOLIDAY_STR",
    palette="Set1",
)
plt.title("Weekly Sales by Store and Holiday")
plt.xlabel("Store ID")
plt.ylabel("Total Weekly Sales ($)")
plt.legend(title="Is Holiday")
plt.tight_layout()
plt.savefig("charts/weekly_sales_by_store_and_holiday.png", dpi=300, bbox_inches="tight")
plt.show()

# 2. Weekly Sales by Temperature and Year
temp_year = df.dropna(subset=["STORE_TEMPERATURE", "STORE_WEEKLY_SALES", "YEAR"]).copy()
temp_year["TEMP_BIN"] = pd.cut(temp_year["STORE_TEMPERATURE"], bins=12)
temp_year_agg = (
    temp_year.groupby(["TEMP_BIN", "YEAR"], observed=False, as_index=False)["STORE_WEEKLY_SALES"]
    .mean()
)
temp_year_agg["TEMP_MID"] = temp_year_agg["TEMP_BIN"].apply(lambda x: x.mid).astype(float)
plt.figure(figsize=(11, 5))
sns.lineplot(
    data=temp_year_agg,
    x="TEMP_MID",
    y="STORE_WEEKLY_SALES",
    hue="YEAR",
    marker="o",
    palette="tab10",
)
plt.title("Average Weekly Sales by Temperature and Year")
plt.xlabel("Temperature (°F)")
plt.ylabel("Average Weekly Sales ($)")
plt.legend(title="Year")
plt.tight_layout()
plt.savefig("charts/weekly_sales_by_temp_and_year.png", dpi=300, bbox_inches="tight")
plt.show()

# 3. Weekly Sales by Store Size
size_sales = (
    df.dropna(subset=["STORE_SIZE", "STORE_WEEKLY_SALES"])
    .groupby(["STORE_ID", "STORE_SIZE"], as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
)
plt.figure(figsize=(10, 5))
sns.regplot(
    data=size_sales,
    x="STORE_SIZE",
    y="STORE_WEEKLY_SALES",
    scatter_kws={"alpha": 0.75, "color": "#1f4e78"},
    line_kws={"color": "#d95f02"},
)
plt.title("Total Weekly Sales by Store Size")
plt.xlabel("Store Size (sq ft)")
plt.ylabel("Total Weekly Sales ($)")
plt.tight_layout()
plt.savefig("charts/weekly_sales_by_store_size.png", dpi=300, bbox_inches="tight")
plt.show()

# 4. Weekly Sales by Store Type and Month
type_month = (
    df.dropna(subset=["STORE_TYPE", "STORE_WEEKLY_SALES"])
    .groupby(["MONTH", "STORE_TYPE"], as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
)
plt.figure(figsize=(11, 5))
sns.lineplot(
    data=type_month,
    x="MONTH",
    y="STORE_WEEKLY_SALES",
    hue="STORE_TYPE",
    marker="o",
    palette="Set2",
)
plt.xticks(range(1, 13))
plt.title("Total Weekly Sales by Store Type and Month")
plt.xlabel("Month")
plt.ylabel("Total Weekly Sales ($)")
plt.legend(title="Store Type")
plt.tight_layout()
plt.savefig("charts/weekly_sales_by_store_type_and_month.png", dpi=300, bbox_inches="tight")
plt.show()

# 5. Markdown Sales by Year and Store
markdown_year_store = (
    df.dropna(subset=["STORE_ID", "YEAR", "TOTAL_MARKDOWN"])
    .groupby(["STORE_ID", "YEAR"], as_index=False)["TOTAL_MARKDOWN"]
    .sum()
)
plt.figure(figsize=(16, 6))
sns.barplot(
    data=markdown_year_store,
    x="STORE_ID",
    y="TOTAL_MARKDOWN",
    hue="YEAR",
    palette="Set2",
)
plt.title("Total Markdown Sales by Year and Store")
plt.xlabel("Store ID")
plt.ylabel("Total Markdown ($)")
plt.legend(title="Year")
plt.tight_layout()
plt.savefig("charts/markdown_sales_by_year_and_store.png", dpi=300, bbox_inches="tight")
plt.show()

# 6. Weekly Sales by Store Type
store_type_sales = (
    df.dropna(subset=["STORE_TYPE", "STORE_WEEKLY_SALES"])
    .groupby("STORE_TYPE", as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
)
plt.figure(figsize=(8, 5))
sns.barplot(
    data=store_type_sales,
    x="STORE_TYPE",
    y="STORE_WEEKLY_SALES",
    hue="STORE_TYPE",
    palette="Set2",
    legend=False,
)
plt.title("Total Weekly Sales by Store Type")
plt.xlabel("Store Type")
plt.ylabel("Total Weekly Sales ($)")
plt.tight_layout()
plt.savefig("charts/sales_by_store_type.png", dpi=300, bbox_inches="tight")
plt.show()

# 7. Fuel Price by Year
fuel_year = (
    df.dropna(subset=["FUEL_PRICE", "YEAR"])
    .groupby("YEAR", as_index=False)["FUEL_PRICE"]
    .mean()
)
plt.figure(figsize=(8, 5))
sns.barplot(
    data=fuel_year,
    x="YEAR",
    y="FUEL_PRICE",
    hue="YEAR",
    palette="Blues_d",
    legend=False,
)
plt.title("Average Fuel Price by Year")
plt.xlabel("Year")
plt.ylabel("Average Fuel Price ($)")
plt.tight_layout()
plt.savefig("charts/fuel_price_by_year.png", dpi=300, bbox_inches="tight")
plt.show()

# 8. Weekly Sales by Year, Month, and Date (Over Time)
weekly_trend = (
    df.groupby(["STORE_DATE", "ISHOLIDAY_STR"], as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
)
plt.figure(figsize=(12, 5))
sns.lineplot(data=weekly_trend, x="STORE_DATE", y="STORE_WEEKLY_SALES", label="Total Weekly Sales")
holidays = weekly_trend[weekly_trend["ISHOLIDAY_STR"] == "True"]
plt.scatter(holidays["STORE_DATE"], holidays["STORE_WEEKLY_SALES"], color="red", zorder=5, label="Holiday Week")
plt.title("Weekly Sales by Year, Month, and Date (Holiday vs. Non-Holiday)")
plt.xlabel("Date")
plt.ylabel("Weekly Sales ($)")
plt.legend()
plt.tight_layout()
plt.savefig("charts/weekly_sales_trend.png", dpi=300, bbox_inches="tight")
plt.show()

# 9. Weekly Sales by CPI
cpi_sales = df.dropna(subset=["CPI", "STORE_WEEKLY_SALES"]).copy()
cpi_sales["CPI_BIN"] = pd.cut(cpi_sales["CPI"], bins=15)
cpi_agg = (
    cpi_sales.groupby("CPI_BIN", observed=False, as_index=False)["STORE_WEEKLY_SALES"]
    .mean()
)
cpi_agg["CPI_MID"] = cpi_agg["CPI_BIN"].apply(lambda x: x.mid).astype(float)
plt.figure(figsize=(10, 5))
sns.lineplot(data=cpi_agg, x="CPI_MID", y="STORE_WEEKLY_SALES", marker="o", color="#1f4e78")
plt.title("Average Weekly Sales by CPI")
plt.xlabel("Consumer Price Index (CPI)")
plt.ylabel("Average Weekly Sales ($)")
plt.tight_layout()
plt.savefig("charts/weekly_sales_by_cpi.png", dpi=300, bbox_inches="tight")
plt.show()

# 10. Department-Wise Weekly Sales
dept_sales = (
    df.dropna(subset=["DEPT_ID", "STORE_WEEKLY_SALES"])
    .groupby("DEPT_ID", as_index=False)["STORE_WEEKLY_SALES"]
    .sum()
    .sort_values("STORE_WEEKLY_SALES", ascending=False)
)
plt.figure(figsize=(18, 6))
sns.barplot(
    data=dept_sales,
    x="DEPT_ID",
    y="STORE_WEEKLY_SALES",
    order=dept_sales["DEPT_ID"],
    color="#2b5c8f",
)
plt.xticks(rotation=90)
plt.title("Department-Wise Total Weekly Sales")
plt.xlabel("Department ID")
plt.ylabel("Total Weekly Sales ($)")
plt.tight_layout()
plt.savefig("charts/department_wise_weekly_sales.png", dpi=300, bbox_inches="tight")
plt.show()

# Bonus: Correlation Heatmap
corr_cols = [
    "STORE_WEEKLY_SALES",
    "STORE_SIZE",
    "FUEL_PRICE",
    "STORE_TEMPERATURE",
    "UNEMPLOYMENT",
    "CPI",
    "TOTAL_MARKDOWN",
]
avail_corr_cols = [c for c in corr_cols if c in df.columns]
plt.figure(figsize=(9, 7))
sns.heatmap(df[avail_corr_cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Correlation: Weekly Sales vs. Store Size, Macro Factors & Markdowns")
plt.tight_layout()
plt.savefig("charts/correlation_heatmap.png", dpi=300, bbox_inches="tight")
plt.show()
