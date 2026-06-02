import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np
import os

os.makedirs("outputs", exist_ok=True)

PALETTE = ["#1A5276", "#2874A6", "#5DADE2", "#A9CCE3", "#D6EAF8",
           "#1E8449", "#52BE80", "#F39C12", "#E74C3C", "#8E44AD"]
sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

def plot_monthly_revenue(monthly_df):
    fig, axes = plt.subplots(1, 2, figsize=(16, 5))
    fig.suptitle("Monthly Revenue Trend", fontsize=16, fontweight="bold", y=1.02)

    months = [str(m) for m in monthly_df.index]
    revenue = monthly_df["revenue"].values

    # Revenue line
    axes[0].plot(months, revenue, color=PALETTE[0], linewidth=2.5, marker="o", markersize=4)
    axes[0].fill_between(months, revenue, alpha=0.12, color=PALETTE[0])
    axes[0].set_title("Monthly Revenue")
    axes[0].set_xlabel("Month")
    axes[0].set_ylabel("Revenue ($)")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[0].set_xticks(range(0, len(months), 3))
    axes[0].set_xticklabels(months[::3], rotation=45, ha="right")

    # Order count bar
    axes[1].bar(months, monthly_df["orders"].values, color=PALETTE[1], alpha=0.8)
    axes[1].set_title("Monthly Order Count")
    axes[1].set_xlabel("Month")
    axes[1].set_ylabel("Orders")
    axes[1].set_xticks(range(0, len(months), 3))
    axes[1].set_xticklabels(months[::3], rotation=45, ha="right")

    plt.tight_layout()
    plt.savefig("outputs/monthly_revenue.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/monthly_revenue.png")

def plot_top_products(top_products_df):
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(top_products_df))]
    bars = ax.barh(top_products_df["product_name"], top_products_df["total_revenue"],
                   color=colors, edgecolor="white", height=0.7)

    for bar, val in zip(bars, top_products_df["total_revenue"]):
        ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height() / 2,
                f"${val:,.0f}", va="center", fontsize=9)

    ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Total Revenue ($)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig("outputs/top_products.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/top_products.png")

def plot_category_revenue(category_df):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("Revenue by Category", fontsize=14, fontweight="bold")

    colors = PALETTE[:len(category_df)]

    # Bar chart
    axes[0].bar(category_df["category"], category_df["total_revenue"],
                color=colors, edgecolor="white")
    axes[0].set_title("Total Revenue")
    axes[0].set_ylabel("Revenue ($)")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[0].set_xticklabels(category_df["category"], rotation=30, ha="right")

    # Pie chart
    axes[1].pie(category_df["total_revenue"], labels=category_df["category"],
                colors=colors, autopct="%1.1f%%", startangle=140,
                wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    axes[1].set_title("Revenue Share")

    plt.tight_layout()
    plt.savefig("outputs/category_revenue.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/category_revenue.png")

def plot_rfm_segments(rfm_df):
    seg_counts = rfm_df["segment"].value_counts()
    seg_monetary = rfm_df.groupby("segment")["monetary"].mean().round(2)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("RFM Customer Segmentation", fontsize=14, fontweight="bold")

    colors = PALETTE[:len(seg_counts)]

    axes[0].bar(seg_counts.index, seg_counts.values, color=colors, edgecolor="white")
    axes[0].set_title("Customers per Segment")
    axes[0].set_ylabel("Number of Customers")
    axes[0].set_xticklabels(seg_counts.index, rotation=30, ha="right")
    for i, v in enumerate(seg_counts.values):
        axes[0].text(i, v + 2, str(v), ha="center", fontsize=9)

    axes[1].bar(seg_monetary.index, seg_monetary.values, color=colors, edgecolor="white")
    axes[1].set_title("Avg Lifetime Value per Segment")
    axes[1].set_ylabel("Avg Monetary Value ($)")
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[1].set_xticklabels(seg_monetary.index, rotation=30, ha="right")

    plt.tight_layout()
    plt.savefig("outputs/rfm_segments.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/rfm_segments.png")

def plot_order_status(status_df):
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = [PALETTE[0], PALETTE[2], "#E74C3C", "#F39C12"]
    bars = ax.bar(status_df["status"], status_df["total_orders"],
                  color=colors[:len(status_df)], edgecolor="white")
    for bar, pct in zip(bars, status_df["percentage"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                f"{pct}%", ha="center", fontsize=10, fontweight="bold")
    ax.set_title("Order Status Breakdown", fontsize=14, fontweight="bold")
    ax.set_ylabel("Number of Orders")
    plt.tight_layout()
    plt.savefig("outputs/order_status.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/order_status.png")

def plot_payment_methods(payment_df):
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = PALETTE[:len(payment_df)]
    ax.barh(payment_df["payment_method"], payment_df["total_orders"],
            color=colors, edgecolor="white")
    ax.set_title("Orders by Payment Method", fontsize=13, fontweight="bold")
    ax.set_xlabel("Number of Orders")
    for i, v in enumerate(payment_df["total_orders"]):
        ax.text(v + 5, i, str(v), va="center", fontsize=9)
    plt.tight_layout()
    plt.savefig("outputs/payment_methods.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/payment_methods.png")

def plot_profit_margin(profit_df):
    fig, ax = plt.subplots(figsize=(13, 6))
    colors = [PALETTE[0] if m >= 40 else PALETTE[7] for m in profit_df["profit_margin_pct"]]
    bars = ax.barh(profit_df["product_name"], profit_df["profit_margin_pct"],
                   color=colors, edgecolor="white")
    ax.axvline(40, color="red", linestyle="--", linewidth=1.2, label="40% target")
    for bar, val in zip(bars, profit_df["profit_margin_pct"]):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{val}%", va="center", fontsize=8)
    ax.set_title("Product Profit Margins (Top 15)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Profit Margin (%)")
    ax.invert_yaxis()
    ax.legend()
    plt.tight_layout()
    plt.savefig("outputs/profit_margins.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: outputs/profit_margins.png")
