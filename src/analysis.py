import pandas as pd
import numpy as np

def load_dataframes():
    customers  = pd.read_csv("data/customers.csv",   parse_dates=["registration_date"])
    products   = pd.read_csv("data/products.csv")
    orders     = pd.read_csv("data/orders.csv",      parse_dates=["order_date"])
    order_items = pd.read_csv("data/order_items.csv")
    return customers, products, orders, order_items

def data_quality_report(customers, products, orders, order_items):
    print("=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    for name, df in [("Customers", customers), ("Products", products),
                     ("Orders", orders), ("Order Items", order_items)]:
        print(f"\n{name} ({len(df):,} rows x {len(df.columns)} cols)")
        nulls = df.isnull().sum()
        if nulls.any():
            print(f"  Nulls: {nulls[nulls > 0].to_dict()}")
        else:
            print("  No missing values")
        dupes = df.duplicated().sum()
        print(f"  Duplicates: {dupes}")
    print()

def orders_eda(orders):
    print("=" * 60)
    print("ORDERS EDA")
    print("=" * 60)

    delivered = orders[orders["status"] == "Delivered"]

    print(f"\nDate range      : {orders['order_date'].min().date()} to {orders['order_date'].max().date()}")
    print(f"Total orders    : {len(orders):,}")
    print(f"Delivered orders: {len(delivered):,} ({len(delivered)/len(orders)*100:.1f}%)")
    print(f"\nOrder Total Stats:")
    print(delivered["order_total"].describe().round(2).to_string())

    orders["year_month"] = orders["order_date"].dt.to_period("M")
    monthly = orders[orders["status"] != "Cancelled"].groupby("year_month")["order_total"].agg(["sum", "count", "mean"])
    monthly.columns = ["revenue", "orders", "avg_order_value"]

    peak_month = monthly["revenue"].idxmax()
    print(f"\nPeak revenue month : {peak_month} (${monthly.loc[peak_month, 'revenue']:,.2f})")
    print(f"Avg monthly revenue: ${monthly['revenue'].mean():,.2f}")
    print()
    return monthly

def customer_eda(customers, orders):
    print("=" * 60)
    print("CUSTOMER EDA")
    print("=" * 60)

    active = orders[orders["status"] != "Cancelled"]["customer_id"].nunique()
    print(f"\nTotal customers  : {len(customers):,}")
    print(f"Active customers : {active:,} ({active/len(customers)*100:.1f}%)")

    print(f"\nCity distribution (top 5):")
    print(customers["city"].value_counts().head().to_string())

    print(f"\nAge group distribution:")
    print(customers["age_group"].value_counts().to_string())

    # Repeat purchase rate
    order_counts = orders[orders["status"] != "Cancelled"].groupby("customer_id").size()
    repeat = (order_counts > 1).sum()
    print(f"\nRepeat customers : {repeat:,} ({repeat/active*100:.1f}%)")
    print(f"Avg orders/customer: {order_counts.mean():.2f}")
    print()
    return order_counts

def rfm_analysis(orders):
    print("=" * 60)
    print("RFM SEGMENTATION")
    print("=" * 60)

    snapshot_date = orders["order_date"].max() + pd.Timedelta(days=1)
    clean_orders = orders[orders["status"] != "Cancelled"]

    rfm = clean_orders.groupby("customer_id").agg(
        recency   = ("order_date",  lambda x: (snapshot_date - x.max()).days),
        frequency = ("order_id",    "count"),
        monetary  = ("order_total", "sum")
    ).reset_index()

    rfm["R_score"] = pd.qcut(rfm["recency"].rank(method="first"),   5, labels=[5,4,3,2,1]).astype(int)
    rfm["F_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["M_score"] = pd.qcut(rfm["monetary"].rank(method="first"),  5, labels=[1,2,3,4,5]).astype(int)
    rfm["RFM_score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

    def segment(score):
        if score >= 13: return "Champions"
        elif score >= 10: return "Loyal Customers"
        elif score >= 7: return "Potential Loyalists"
        elif score >= 5: return "At Risk"
        else: return "Lost"

    rfm["segment"] = rfm["RFM_score"].apply(segment)

    print("\nRFM Segment Distribution:")
    seg_summary = rfm.groupby("segment").agg(
        customers = ("customer_id", "count"),
        avg_monetary = ("monetary", "mean"),
        avg_frequency = ("frequency", "mean")
    ).round(2)
    print(seg_summary.to_string())
    print()
    return rfm

def product_eda(products, order_items, orders):
    print("=" * 60)
    print("PRODUCT EDA")
    print("=" * 60)

    clean_items = order_items.merge(
        orders[orders["status"] != "Cancelled"][["order_id"]], on="order_id"
    )
    merged = clean_items.merge(products, on="product_id")

    cat_rev = merged.groupby("category")["line_total"].sum().sort_values(ascending=False)
    print(f"\nRevenue by Category:")
    for cat, rev in cat_rev.items():
        print(f"  {cat:<18}: ${rev:>10,.2f}")

    top5 = merged.groupby("product_name")["line_total"].sum().nlargest(5)
    print(f"\nTop 5 Products by Revenue:")
    for prod, rev in top5.items():
        print(f"  {prod:<30}: ${rev:>8,.2f}")
    print()
    return merged

def run_full_eda():
    customers, products, orders, order_items = load_dataframes()
    data_quality_report(customers, products, orders, order_items)
    monthly = orders_eda(orders)
    order_counts = customer_eda(customers, orders)
    rfm = rfm_analysis(orders)
    merged = product_eda(products, order_items, orders)
    return customers, products, orders, order_items, rfm, merged

if __name__ == "__main__":
    run_full_eda()
