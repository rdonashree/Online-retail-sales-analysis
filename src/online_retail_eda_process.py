"""
Online Retail EDA Process for Google Colab

How to use:
1. Open Google Colab.
2. Upload the Online Retail.xlsx dataset.
3. Copy and run this file cell by cell, or upload this .py file and run it.
4. Download the exported CSV files and use them in Power BI.
"""

from google.colab import files
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


pd.set_option("display.max_columns", None)
sns.set_theme(style="whitegrid")


# 1. Upload dataset
uploaded = files.upload()


# 2. Load dataset
df = pd.read_excel("Online Retail.xlsx")

print("Dataset shape:", df.shape)
display(df.head())
display(df.info())
display(df.describe())


# 3. Data quality checks
print("Missing values:")
display(df.isnull().sum().sort_values(ascending=False))

print("Duplicate rows:", df.duplicated().sum())

print("Unique values:")
display(df.nunique().sort_values(ascending=False))


# 4. Data cleaning
retail = df.copy()

retail = retail.drop_duplicates()
retail["InvoiceDate"] = pd.to_datetime(retail["InvoiceDate"])

# CustomerID is required for customer analysis and RFM segmentation.
retail = retail.dropna(subset=["CustomerID"])
retail["CustomerID"] = retail["CustomerID"].astype(int).astype(str)

# Remove cancelled invoices, returns, and invalid prices.
retail = retail[~retail["InvoiceNo"].astype(str).str.startswith("C")]
retail = retail[retail["Quantity"] > 0]
retail = retail[retail["UnitPrice"] > 0]
retail = retail.dropna(subset=["Description"])

retail["Revenue"] = retail["Quantity"] * retail["UnitPrice"]

print("Cleaned dataset shape:", retail.shape)
display(retail.head())


# 5. Feature engineering
retail["InvoiceMonth"] = retail["InvoiceDate"].dt.to_period("M").astype(str)
retail["InvoiceDateOnly"] = retail["InvoiceDate"].dt.date
retail["Year"] = retail["InvoiceDate"].dt.year
retail["Month"] = retail["InvoiceDate"].dt.month
retail["MonthName"] = retail["InvoiceDate"].dt.month_name()
retail["DayName"] = retail["InvoiceDate"].dt.day_name()
retail["Hour"] = retail["InvoiceDate"].dt.hour


# 6. KPI summary
total_revenue = retail["Revenue"].sum()
total_orders = retail["InvoiceNo"].nunique()
total_customers = retail["CustomerID"].nunique()
total_products = retail["StockCode"].nunique()
total_countries = retail["Country"].nunique()
average_order_value = total_revenue / total_orders

kpi_summary = pd.DataFrame(
    {
        "Metric": [
            "Total Revenue",
            "Total Orders",
            "Total Customers",
            "Total Products",
            "Total Countries",
            "Average Order Value",
        ],
        "Value": [
            total_revenue,
            total_orders,
            total_customers,
            total_products,
            total_countries,
            average_order_value,
        ],
    }
)

display(kpi_summary)


# 7. Analysis tables
monthly_revenue = (
    retail.groupby("InvoiceMonth", as_index=False)
    .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"))
)

country_revenue = (
    retail.groupby("Country", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
    )
    .sort_values("Revenue", ascending=False)
)

product_revenue = (
    retail.groupby(["StockCode", "Description"], as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
    )
    .sort_values("Revenue", ascending=False)
)

customer_revenue = (
    retail.groupby("CustomerID", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Quantity=("Quantity", "sum"),
    )
    .sort_values("Revenue", ascending=False)
)

display(monthly_revenue.head())
display(country_revenue.head(10))
display(product_revenue.head(10))
display(customer_revenue.head(10))


# 8. Monthly revenue visualization
plt.figure(figsize=(14, 6))
sns.lineplot(data=monthly_revenue, x="InvoiceMonth", y="Revenue", marker="o")
plt.title("Monthly Revenue Trend")
plt.xlabel("Invoice Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# 9. Top countries visualization
plt.figure(figsize=(10, 6))
sns.barplot(data=country_revenue.head(10), x="Revenue", y="Country")
plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Country")
plt.tight_layout()
plt.show()


# 10. Top products visualization
plt.figure(figsize=(10, 7))
sns.barplot(data=product_revenue.head(10), x="Revenue", y="Description")
plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Product")
plt.tight_layout()
plt.show()


# 11. Orders by day visualization
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
orders_by_day = retail.groupby("DayName", as_index=False)["InvoiceNo"].nunique()
orders_by_day["DayName"] = pd.Categorical(
    orders_by_day["DayName"],
    categories=day_order,
    ordered=True,
)
orders_by_day = orders_by_day.sort_values("DayName")

plt.figure(figsize=(10, 5))
sns.barplot(data=orders_by_day, x="DayName", y="InvoiceNo")
plt.title("Orders by Day of Week")
plt.xlabel("Day")
plt.ylabel("Orders")
plt.tight_layout()
plt.show()


# 12. Orders by hour visualization
orders_by_hour = retail.groupby("Hour", as_index=False)["InvoiceNo"].nunique()

plt.figure(figsize=(10, 5))
sns.barplot(data=orders_by_hour, x="Hour", y="InvoiceNo")
plt.title("Orders by Hour")
plt.xlabel("Hour")
plt.ylabel("Orders")
plt.tight_layout()
plt.show()


# 13. RFM customer segmentation
snapshot_date = retail["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = retail.groupby("CustomerID").agg(
    {
        "InvoiceDate": lambda x: (snapshot_date - x.max()).days,
        "InvoiceNo": "nunique",
        "Revenue": "sum",
    }
).reset_index()

rfm.columns = ["CustomerID", "Recency", "Frequency", "Monetary"]

rfm["R_Score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1])
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4])
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 4, labels=[1, 2, 3, 4])


def segment_customer(row):
    r = int(row["R_Score"])
    f = int(row["F_Score"])
    m = int(row["M_Score"])

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r <= 2 and m >= 3:
        return "High Value At Risk"
    if r >= 3 and f <= 2:
        return "New Customers"
    return "Others"


rfm["Segment"] = rfm.apply(segment_customer, axis=1)

segment_summary = (
    rfm.groupby("Segment", as_index=False)
    .agg(Customers=("CustomerID", "count"), Revenue=("Monetary", "sum"))
    .sort_values("Revenue", ascending=False)
)

display(rfm.head())
display(segment_summary)


# 14. Customer segment visualization
plt.figure(figsize=(10, 5))
sns.barplot(data=segment_summary, x="Revenue", y="Segment")
plt.title("Revenue by Customer Segment")
plt.xlabel("Revenue")
plt.ylabel("Segment")
plt.tight_layout()
plt.show()


# 15. Export files for Power BI
retail.to_csv("online_retail_cleaned.csv", index=False)
rfm.to_csv("customer_rfm_segments.csv", index=False)
monthly_revenue.to_csv("monthly_revenue.csv", index=False)
country_revenue.to_csv("country_revenue.csv", index=False)
product_revenue.to_csv("product_revenue.csv", index=False)
customer_revenue.to_csv("customer_revenue.csv", index=False)
segment_summary.to_csv("segment_summary.csv", index=False)
kpi_summary.to_csv("kpi_summary.csv", index=False)

files.download("online_retail_cleaned.csv")
files.download("customer_rfm_segments.csv")
files.download("monthly_revenue.csv")
files.download("country_revenue.csv")
files.download("product_revenue.csv")
files.download("customer_revenue.csv")
files.download("segment_summary.csv")
files.download("kpi_summary.csv")

