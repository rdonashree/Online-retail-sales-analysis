# Online Retail Sales Analysis

Data analysis project on online retail transactions using Python, Pandas, Matplotlib, Seaborn, and Power BI.

This project analyzes the **Online Retail dataset** to understand sales performance, customer behavior, product demand, and retention opportunities.

The goal is to answer:

> Which customers, products, countries, and time periods drive revenue, and what actions can improve business performance?

## Final Deliverables

1. **README file**
   - `README.md`

2. **EDA Python file for Google Colab**
   - `src/online_retail_eda_process.py`

3. **Dashboard image**
   - `outputs/attractive_dashboard_image.png`

## Dataset

Use the **Online Retail.xlsx** dataset.

Main columns:

- `InvoiceNo`
- `StockCode`
- `Description`
- `Quantity`
- `InvoiceDate`
- `UnitPrice`
- `CustomerID`
- `Country`

## Tools Used

- Python
- Google Colab
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Power BI

## EDA Process

The Python EDA process includes:

- Loading the Online Retail Excel file
- Checking dataset shape, data types, missing values, duplicates, and unique values
- Removing cancelled invoices
- Removing negative quantities and invalid prices
- Removing missing customer records
- Creating revenue and date-based columns
- Calculating business KPIs
- Analyzing revenue by month, country, product, customer, day, and hour
- Creating RFM customer segmentation
- Exporting cleaned files for Power BI

Run the EDA file in Google Colab:

```python
src/online_retail_eda_process.py
```

## Key Business Questions

1. What is the total revenue?
2. How many orders, customers, and products does the business have?
3. Which countries generate the most revenue?
4. Which products generate the most revenue?
5. Which customers are the most valuable?
6. What is the monthly revenue trend?
7. Which days and hours have the highest order volume?
8. Which customers are champions, loyal customers, new customers, or at risk?
9. What recommendations can improve revenue and retention?

## Dashboard Preview

![Online Retail Dashboard](outputs/attractive_dashboard_image.png)

## Power BI Dashboard Pages

### Page 1: Executive Overview

Recommended visuals:

- Card: Total Revenue
- Card: Total Orders
- Card: Total Customers
- Card: Average Order Value
- Line chart: Monthly Revenue Trend
- Bar chart: Revenue by Country
- Bar chart: Top Products by Revenue
- Slicers: Country, Month

### Page 2: Customer Analysis

Recommended visuals:

- Bar chart: Revenue by Customer Segment
- Scatter plot: Frequency vs Monetary
- Table: CustomerID, Recency, Frequency, Monetary, Segment
- Card: Repeat Customer Rate
- Slicer: Customer Segment

### Page 3: Product Analysis

Recommended visuals:

- Bar chart: Top Products by Revenue
- Bar chart: Top Products by Quantity
- Matrix: Product by Country Revenue
- Slicers: Country, Month, Product

## Power BI DAX Measures

```DAX
Total Revenue = SUM(online_retail_cleaned[Revenue])
```

```DAX
Total Orders = DISTINCTCOUNT(online_retail_cleaned[InvoiceNo])
```

```DAX
Total Customers = DISTINCTCOUNT(online_retail_cleaned[CustomerID])
```

```DAX
Total Quantity = SUM(online_retail_cleaned[Quantity])
```

```DAX
Average Order Value = DIVIDE([Total Revenue], [Total Orders])
```

```DAX
Repeat Customer Rate =
VAR RepeatCustomers =
    COUNTROWS(
        FILTER(
            VALUES(online_retail_cleaned[CustomerID]),
            CALCULATE(DISTINCTCOUNT(online_retail_cleaned[InvoiceNo])) > 1
        )
    )
RETURN
    DIVIDE(RepeatCustomers, [Total Customers])
```

## Final Insights

- Revenue is usually concentrated among a small group of high-value customers.
- The United Kingdom is often the strongest market in the Online Retail dataset.
- Some customers spend heavily but have not purchased recently, making them strong win-back targets.
- Monthly revenue trends help identify seasonal demand.
- Top-selling products should be promoted and bundled to increase average order value.

## Business Recommendations

- Launch win-back campaigns for high-value at-risk customers.
- Create loyalty rewards for champion and loyal customers.
- Promote top products in the highest-performing countries.
- Prepare inventory before peak sales months.
- Use RFM segmentation to personalize marketing campaigns.
- Track revenue, orders, average order value, repeat customer rate, and customer segment movement every month.

## Resume Bullet

Built an Online Retail revenue intelligence project using Python, Google Colab, and Power BI to clean transaction data, perform EDA, create RFM customer segments, analyze revenue trends, and design an executive dashboard with actionable business recommendations.

