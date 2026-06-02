import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

CATEGORIES = {
    "Electronics":    ["Wireless Earbuds", "Smart Watch", "Bluetooth Speaker", "USB-C Hub", "Laptop Stand",
                       "Mechanical Keyboard", "Webcam HD", "External SSD", "Monitor 24inch", "Phone Case"],
    "Fashion":        ["Running Shoes", "Casual T-Shirt", "Denim Jacket", "Leather Wallet", "Sports Cap",
                       "Sunglasses", "Backpack", "Wrist Watch", "Sneakers", "Hoodie"],
    "Home & Kitchen": ["Air Fryer", "Coffee Maker", "Blender", "Non-stick Pan", "Water Bottle",
                       "Knife Set", "Cutting Board", "Dish Rack", "Food Container", "Electric Kettle"],
    "Books":          ["Python for Data Analysis", "SQL Mastery", "Business Intelligence", "Clean Code",
                       "Data Science Handbook", "Machine Learning Basics", "Deep Work", "Atomic Habits",
                       "The Lean Startup", "Zero to One"],
    "Sports":         ["Yoga Mat", "Resistance Bands", "Dumbbell Set", "Jump Rope", "Protein Shaker",
                       "Running Belt", "Gym Gloves", "Foam Roller", "Pull-up Bar", "Cycling Helmet"]
}

CITIES = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat",
          "Dubai", "Abu Dhabi", "Riyadh", "Doha", "Kuwait City"]

def generate_customers(n=800):
    customers = []
    for i in range(1, n + 1):
        reg_date = datetime(2022, 1, 1) + timedelta(days=random.randint(0, 900))
        customers.append({
            "customer_id": f"CUST{i:04d}",
            "name": f"Customer_{i}",
            "email": f"customer{i}@email.com",
            "city": random.choice(CITIES),
            "registration_date": reg_date.strftime("%Y-%m-%d"),
            "age_group": random.choice(["18-24", "25-34", "35-44", "45-54", "55+"]),
            "gender": random.choice(["Male", "Female"])
        })
    return pd.DataFrame(customers)

def generate_products():
    products = []
    pid = 1
    for category, items in CATEGORIES.items():
        for item in items:
            base_price = {
                "Electronics": random.uniform(20, 300),
                "Fashion":      random.uniform(10, 150),
                "Home & Kitchen": random.uniform(15, 200),
                "Books":        random.uniform(8, 40),
                "Sports":       random.uniform(10, 120)
            }[category]
            products.append({
                "product_id": f"PROD{pid:03d}",
                "product_name": item,
                "category": category,
                "price": round(base_price, 2),
                "cost_price": round(base_price * random.uniform(0.4, 0.65), 2)
            })
            pid += 1
    return pd.DataFrame(products)

def generate_orders(customers_df, products_df, n=5000):
    orders, order_items = [], []
    oid = 1

    product_weights = np.random.dirichlet(np.ones(len(products_df)) * 2)

    for _ in range(n):
        customer = customers_df.sample(1).iloc[0]
        reg_date = datetime.strptime(customer["registration_date"], "%Y-%m-%d")
        order_date = reg_date + timedelta(days=random.randint(1, 900))
        if order_date > datetime(2024, 12, 31):
            order_date = datetime(2024, 12, 31)

        # Seasonal boost: higher sales in Oct-Dec
        month = order_date.month
        if month in [10, 11, 12]:
            n_items = random.randint(1, 5)
        else:
            n_items = random.randint(1, 3)

        selected_products = products_df.sample(n=min(n_items, len(products_df)),
                                                weights=product_weights, replace=False)

        order_total = 0
        for _, product in selected_products.iterrows():
            qty = random.randint(1, 4)
            line_total = round(product["price"] * qty, 2)
            order_total += line_total
            order_items.append({
                "order_id": f"ORD{oid:05d}",
                "product_id": product["product_id"],
                "quantity": qty,
                "unit_price": product["price"],
                "line_total": line_total
            })

        status = random.choices(["Delivered", "Shipped", "Cancelled", "Returned"],
                                weights=[75, 12, 8, 5])[0]

        orders.append({
            "order_id": f"ORD{oid:05d}",
            "customer_id": customer["customer_id"],
            "order_date": order_date.strftime("%Y-%m-%d"),
            "status": status,
            "order_total": round(order_total, 2),
            "payment_method": random.choice(["Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet"])
        })
        oid += 1

    return pd.DataFrame(orders), pd.DataFrame(order_items)

def generate_and_save_all(output_dir="data"):
    print("Generating customers...")
    customers = generate_customers(800)
    customers.to_csv(f"{output_dir}/customers.csv", index=False)

    print("Generating products...")
    products = generate_products()
    products.to_csv(f"{output_dir}/products.csv", index=False)

    print("Generating orders and order items...")
    orders, order_items = generate_orders(customers, products, 5000)
    orders.to_csv(f"{output_dir}/orders.csv", index=False)
    order_items.to_csv(f"{output_dir}/order_items.csv", index=False)

    print(f"Done! Generated: {len(customers)} customers, {len(products)} products, "
          f"{len(orders)} orders, {len(order_items)} order items.")
    return customers, products, orders, order_items

if __name__ == "__main__":
    generate_and_save_all()
