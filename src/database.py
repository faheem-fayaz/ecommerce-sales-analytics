import sqlite3
import pandas as pd
import os

DB_PATH = "data/ecommerce.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def create_schema():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id     TEXT PRIMARY KEY,
            name            TEXT NOT NULL,
            email           TEXT UNIQUE NOT NULL,
            city            TEXT,
            registration_date DATE,
            age_group       TEXT,
            gender          TEXT
        );

        CREATE TABLE products (
            product_id      TEXT PRIMARY KEY,
            product_name    TEXT NOT NULL,
            category        TEXT NOT NULL,
            price           REAL NOT NULL,
            cost_price      REAL NOT NULL
        );

        CREATE TABLE orders (
            order_id        TEXT PRIMARY KEY,
            customer_id     TEXT NOT NULL,
            order_date      DATE NOT NULL,
            status          TEXT NOT NULL,
            order_total     REAL NOT NULL,
            payment_method  TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id        TEXT NOT NULL,
            product_id      TEXT NOT NULL,
            quantity        INTEGER NOT NULL,
            unit_price      REAL NOT NULL,
            line_total      REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );

        CREATE INDEX idx_orders_customer   ON orders(customer_id);
        CREATE INDEX idx_orders_date       ON orders(order_date);
        CREATE INDEX idx_items_order       ON order_items(order_id);
        CREATE INDEX idx_items_product     ON order_items(product_id);
    """)

    conn.commit()
    conn.close()
    print("Schema created successfully.")

def load_data():
    conn = get_connection()
    for table, file in [("customers", "customers.csv"), ("products", "products.csv"),
                        ("orders", "orders.csv"), ("order_items", "order_items.csv")]:
        df = pd.read_csv(f"data/{file}")
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"  Loaded {len(df):,} rows into '{table}'")
    conn.close()

def run_query(sql, params=None):
    conn = get_connection()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df

# ──────────────────────────────────────────────
# BUSINESS QUERIES
# ──────────────────────────────────────────────

def monthly_revenue():
    return run_query("""
        SELECT
            strftime('%Y-%m', order_date)   AS month,
            COUNT(order_id)                 AS total_orders,
            ROUND(SUM(order_total), 2)      AS revenue,
            ROUND(AVG(order_total), 2)      AS avg_order_value
        FROM orders
        WHERE status != 'Cancelled'
        GROUP BY month
        ORDER BY month
    """)

def top_products_by_revenue(limit=10):
    return run_query(f"""
        SELECT
            p.product_name,
            p.category,
            SUM(oi.quantity)                AS units_sold,
            ROUND(SUM(oi.line_total), 2)    AS total_revenue,
            ROUND(AVG(oi.unit_price), 2)    AS avg_price
        FROM order_items oi
        JOIN products p     ON oi.product_id = p.product_id
        JOIN orders o       ON oi.order_id   = o.order_id
        WHERE o.status != 'Cancelled'
        GROUP BY p.product_id
        ORDER BY total_revenue DESC
        LIMIT {limit}
    """)

def revenue_by_category():
    return run_query("""
        SELECT
            p.category,
            COUNT(DISTINCT o.order_id)      AS total_orders,
            SUM(oi.quantity)                AS units_sold,
            ROUND(SUM(oi.line_total), 2)    AS total_revenue,
            ROUND(AVG(oi.line_total), 2)    AS avg_line_value
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o   ON oi.order_id   = o.order_id
        WHERE o.status != 'Cancelled'
        GROUP BY p.category
        ORDER BY total_revenue DESC
    """)

def customer_lifetime_value(top_n=10):
    return run_query(f"""
        SELECT
            c.customer_id,
            c.city,
            c.age_group,
            COUNT(DISTINCT o.order_id)      AS total_orders,
            ROUND(SUM(o.order_total), 2)    AS lifetime_value,
            ROUND(AVG(o.order_total), 2)    AS avg_order_value,
            MIN(o.order_date)               AS first_order,
            MAX(o.order_date)               AS last_order
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status != 'Cancelled'
        GROUP BY c.customer_id
        ORDER BY lifetime_value DESC
        LIMIT {top_n}
    """)

def order_status_breakdown():
    return run_query("""
        SELECT
            status,
            COUNT(*)                        AS total_orders,
            ROUND(SUM(order_total), 2)      AS total_value,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
        FROM orders
        GROUP BY status
        ORDER BY total_orders DESC
    """)

def revenue_by_city():
    return run_query("""
        SELECT
            c.city,
            COUNT(DISTINCT o.order_id)      AS total_orders,
            ROUND(SUM(o.order_total), 2)    AS total_revenue,
            ROUND(AVG(o.order_total), 2)    AS avg_order_value
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.status != 'Cancelled'
        GROUP BY c.city
        ORDER BY total_revenue DESC
    """)

def payment_method_analysis():
    return run_query("""
        SELECT
            payment_method,
            COUNT(*)                        AS total_orders,
            ROUND(SUM(order_total), 2)      AS total_revenue,
            ROUND(AVG(order_total), 2)      AS avg_order_value
        FROM orders
        WHERE status != 'Cancelled'
        GROUP BY payment_method
        ORDER BY total_orders DESC
    """)

def product_profitability():
    return run_query("""
        SELECT
            p.product_name,
            p.category,
            SUM(oi.quantity)                                        AS units_sold,
            ROUND(SUM(oi.line_total), 2)                           AS revenue,
            ROUND(SUM(oi.quantity * p.cost_price), 2)              AS total_cost,
            ROUND(SUM(oi.line_total) - SUM(oi.quantity * p.cost_price), 2) AS gross_profit,
            ROUND(100.0 * (SUM(oi.line_total) - SUM(oi.quantity * p.cost_price))
                  / SUM(oi.line_total), 2)                         AS profit_margin_pct
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o   ON oi.order_id   = o.order_id
        WHERE o.status != 'Cancelled'
        GROUP BY p.product_id
        ORDER BY gross_profit DESC
        LIMIT 15
    """)

if __name__ == "__main__":
    print("Setting up database...")
    create_schema()
    load_data()
    print("\nSample query - Monthly Revenue:")
    print(monthly_revenue().head())
