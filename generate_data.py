import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)
n_rows = 5000
start_date = datetime(2023, 1, 1)
dates = [start_date + timedelta(days=int(x)) for x in np.random.randint(0, 730, n_rows)]

customers = [f"CUST-{i:04d}" for i in range(1, 201)]
categories = ["Electronics", "Clothing", "Home & Kitchen", "Sports", "Books", "Beauty"]
products = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket", "Sneakers"],
    "Home & Kitchen": ["Blender", "Cookware Set", "Lamp", "Vacuum"],
    "Sports": ["Yoga Mat", "Dumbbells", "Football", "Treadmill"],
    "Books": ["Novel", "Textbook", "Notebook", "Comic"],
    "Beauty": ["Lipstick", "Shampoo", "Perfume", "Face Cream"]
}
payment_modes = ["Credit Card", "Debit Card", "UPI", "PayPal", "Cash on Delivery"]
cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "London", "Toronto", "Sydney"]

rows = []
for i in range(n_rows):
    cat = np.random.choice(categories)
    prod = np.random.choice(products[cat])
    qty = np.random.randint(1, 5)
    price = round(np.random.uniform(10, 500), 2)
    total = round(qty * price, 2)
    rows.append({
        "Order_ID": f"ORD-{i+1:05d}",
        "Date": dates[i].strftime("%Y-%m-%d"),
        "Customer_ID": np.random.choice(customers),
        "Gender": np.random.choice(["Male", "Female"]),
        "Age": int(np.random.randint(18, 70)),
        "City": np.random.choice(cities),
        "Category": cat,
        "Product": prod,
        "Quantity": qty,
        "Unit_Price": price,
        "Total_Amount": total,
        "Payment_Mode": np.random.choice(payment_modes),
        "Rating": int(np.random.randint(1, 6))
    })

df = pd.DataFrame(rows)
os.makedirs("data/raw", exist_ok=True)
df.to_csv("data/raw/ecommerce_data.csv", index=False)
print(f"Generated {len(df)} rows -> data/raw/ecommerce_data.csv")