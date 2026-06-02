# E-Commerce Sales Analytics Pipeline

An end-to-end data analytics project demonstrating SQL, Pandas, RFM segmentation, and data visualization on a synthetic e-commerce dataset.

## Overview

This project simulates a real-world analytics workflow for an e-commerce business. It covers the full pipeline from raw data generation to business insights and charts, using tools commonly used in data analyst roles: **SQLite (SQL)**, **Pandas**, **Matplotlib**, and **Seaborn**.

## Project Structure

```
ecommerce-sales-analytics/
├── main.py                    # Entry point — runs the full pipeline
├── requirements.txt
├── src/
│   ├── data_generator.py      # Generates synthetic customers, products, orders
│   ├── database.py            # SQLite schema, data loading, business SQL queries
│   ├── analysis.py            # Pandas EDA, data quality report, RFM segmentation
│   └── visualizations.py     # Matplotlib/Seaborn charts
├── data/                      # Generated CSV files + SQLite DB (auto-created)
└── outputs/                   # Saved chart images (auto-created)
```

## What the Pipeline Does

### 1. Data Generation
- **800 customers** across 15 cities (India + UAE)
- **50 products** across 5 categories (Electronics, Fashion, Home & Kitchen, Books, Sports)
- **5,000 orders** with realistic seasonal patterns (higher sales in Q4)
- **12,625+ order line items**

### 2. SQL (SQLite)
Business questions answered using SQL queries:

| Query | Description |
|-------|-------------|
| Monthly Revenue | Revenue and order volume by month |
| Top Products | Top 10 products by revenue |
| Category Revenue | Sales breakdown by product category |
| Customer LTV | Top customers by lifetime value |
| Order Status | Delivered vs Cancelled vs Returned rates |
| City Revenue | Top cities by order volume and revenue |
| Payment Methods | Orders and revenue by payment type |
| Product Profitability | Gross profit margin per product |

### 3. Pandas EDA
- Data quality report (null checks, duplicate detection)
- Order statistics (mean, std, quartiles)
- Customer analysis (active rate, repeat purchase rate)
- Peak revenue identification

### 4. RFM Customer Segmentation
Customers segmented using **Recency, Frequency, Monetary** scoring:

| Segment | Description |
|---------|-------------|
| Champions | Recent, frequent, high-value buyers |
| Loyal Customers | Regular buyers with strong spending |
| Potential Loyalists | Promising customers to nurture |
| At Risk | Previously active, now dormant |
| Lost | Lowest recency, frequency, and value |

### 5. Visualizations
Seven charts generated automatically:
- Monthly revenue trend + order volume
- Top 10 products by revenue
- Category revenue (bar + pie)
- RFM customer segment distribution
- Order status breakdown
- Payment method analysis
- Product profit margin comparison

## Sample Results

```
── Monthly Revenue (last 3 months) ──
  month  total_orders   revenue  avg_order_value
2024-10           156  96,454.58           618.30
2024-11           115  71,531.19           622.01
2024-12          1579 970,041.02           614.34

── Revenue by Category ──
Electronics      : $823,185.96
Home & Kitchen   : $548,991.23
Sports           : $442,532.38
Fashion          : $373,708.33
Books            : $167,851.87

── RFM Segments ──
Champions           : 132 customers | Avg LTV $5,128
Loyal Customers     : 241 customers | Avg LTV $3,616
Potential Loyalists : 236 customers | Avg LTV $2,347
At Risk             : 102 customers | Avg LTV $1,596
Lost                :  85 customers | Avg LTV $1,070
```

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| SQLite (via `sqlite3`) | Relational database, SQL queries |
| Pandas | Data manipulation, EDA, RFM analysis |
| NumPy | Numerical operations, data generation |
| Matplotlib | Charts and visualizations |
| Seaborn | Styled statistical plots |

## Getting Started

```bash
# Clone the repo
git clone https://github.com/faheem-fayaz/ecommerce-sales-analytics.git
cd ecommerce-sales-analytics

# Install dependencies
pip install -r requirements.txt

# Run the full pipeline
python main.py
```

Charts will be saved in the `outputs/` folder. The SQLite database will be created at `data/ecommerce.db` and can be explored with any SQL client (e.g., DB Browser for SQLite).

## Key SQL Concepts Demonstrated
- `JOIN` across multiple tables (orders, customers, products, order_items)
- `GROUP BY` with aggregation (`SUM`, `COUNT`, `AVG`, `MIN`, `MAX`)
- `WHERE` filtering and subquery logic
- Window functions (`SUM(...) OVER ()` for percentage calculations)
- `ORDER BY` and `LIMIT` for ranking
- Index creation for query optimization

## Key Pandas Concepts Demonstrated
- `read_csv`, `merge`, `groupby`, `agg`
- `pd.qcut` for quantile-based binning (RFM scoring)
- `dt` accessor for date operations
- `describe()` for statistical summaries
- `value_counts()`, `nunique()`, `isnull()`

## Author

**Faheem Fayaz**  
Data Analyst | SQL • Python • Power BI • Tableau  
[LinkedIn](https://linkedin.com/in/faheem-fayaz) • [GitHub](https://github.com/faheem-fayaz)
