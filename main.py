"""
E-Commerce Sales Analytics Pipeline
====================================
Demonstrates: SQL (SQLite), Pandas EDA, RFM Segmentation, Data Visualizations

Run: python main.py
"""

import os
import sys

def main():
    print("\n" + "=" * 60)
    print("  E-COMMERCE SALES ANALYTICS PIPELINE")
    print("=" * 60)

    # ── STEP 1: Generate Data ──────────────────────────────────
    print("\n[1/5] Generating synthetic e-commerce data...")
    from src.data_generator import generate_and_save_all
    customers, products, orders, order_items = generate_and_save_all()

    # ── STEP 2: Load into SQLite ───────────────────────────────
    print("\n[2/5] Setting up SQLite database and loading data...")
    from src.database import create_schema, load_data
    create_schema()
    load_data()

    # ── STEP 3: Run SQL Business Queries ──────────────────────
    print("\n[3/5] Running SQL business queries...")
    from src.database import (
        monthly_revenue, top_products_by_revenue, revenue_by_category,
        customer_lifetime_value, order_status_breakdown,
        revenue_by_city, payment_method_analysis, product_profitability
    )

    monthly   = monthly_revenue()
    top_prods = top_products_by_revenue(10)
    cat_rev   = revenue_by_category()
    clv       = customer_lifetime_value(10)
    status    = order_status_breakdown()
    cities    = revenue_by_city()
    payments  = payment_method_analysis()
    profits   = product_profitability()

    print("\n── Monthly Revenue (last 6 months) ──")
    print(monthly.tail(6).to_string(index=False))

    print("\n── Top 5 Products by Revenue ──")
    print(top_prods.head(5).to_string(index=False))

    print("\n── Revenue by Category ──")
    print(cat_rev.to_string(index=False))

    print("\n── Order Status Breakdown ──")
    print(status.to_string(index=False))

    print("\n── Top 5 Cities by Revenue ──")
    print(cities.head(5).to_string(index=False))

    print("\n── Payment Method Analysis ──")
    print(payments.to_string(index=False))

    # ── STEP 4: Pandas EDA + RFM ──────────────────────────────
    print("\n[4/5] Running Pandas EDA and RFM segmentation...")
    from src.analysis import run_full_eda
    import pandas as pd
    customers_df, products_df, orders_df, items_df, rfm, merged = run_full_eda()

    # ── STEP 5: Generate Visualizations ───────────────────────
    print("\n[5/5] Generating visualizations...")
    from src.visualizations import (
        plot_monthly_revenue, plot_top_products, plot_category_revenue,
        plot_rfm_segments, plot_order_status, plot_payment_methods,
        plot_profit_margin
    )

    monthly_pd = orders_df[orders_df["status"] != "Cancelled"].copy()
    monthly_pd["year_month"] = orders_df["order_date"].dt.to_period("M")
    monthly_grouped = monthly_pd.groupby("year_month")["order_total"].agg(
        revenue="sum", orders="count", avg_order_value="mean"
    )

    plot_monthly_revenue(monthly_grouped)
    plot_top_products(top_prods)
    plot_category_revenue(cat_rev)
    plot_rfm_segments(rfm)
    plot_order_status(status)
    plot_payment_methods(payments)
    plot_profit_margin(profits)

    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE")
    print("=" * 60)
    print(f"\n  Charts saved to: outputs/")
    print(f"  Database saved:  data/ecommerce.db")
    print(f"\n  Summary:")
    print(f"    Customers     : {len(customers_df):,}")
    print(f"    Products      : {len(products_df):,}")
    print(f"    Orders        : {len(orders_df):,}")
    print(f"    Order Items   : {len(items_df):,}")
    total_rev = monthly["revenue"].sum()
    print(f"    Total Revenue : ${total_rev:,.2f}")
    print()

if __name__ == "__main__":
    main()
