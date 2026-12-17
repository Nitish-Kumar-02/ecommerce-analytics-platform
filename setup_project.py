from pathlib import Path

root = Path(".")
for d in ["data/raw", "src", "app", "tests", "notebooks"]:
    (root / d).mkdir(parents=True, exist_ok=True)

def w(name, text):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print("created", name)

# ---------------- requirements.txt ----------------
w("requirements.txt", r"""streamlit>=1.28.0
pandas>=2.1.0
numpy>=1.24.0
plotly>=5.17.0
scikit-learn>=1.3.0
""")

# ---------------- .gitignore ----------------
w(".gitignore", r"""__pycache__/
*.pyc
.env
venv/
.venv/
data/raw/*.csv
.ipynb_checkpoints
.DS_Store
""")

# ---------------- generate_data.py ----------------
w("generate_data.py", r"""import pandas as pd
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
""")

# ---------------- src/data_prep.py ----------------
w("src/data_prep.py", r'''import pandas as pd

def load_data(path="data/raw/ecommerce_data.csv"):
    """Load and clean the e-commerce dataset."""
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Total_Amount"] = pd.to_numeric(df["Total_Amount"], errors="coerce")
    df = df.dropna(subset=["Total_Amount", "Customer_ID"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    return df

def kpi_summary(df):
    """Return key business metrics."""
    return {
        "total_revenue": df["Total_Amount"].sum(),
        "total_orders": df["Order_ID"].nunique(),
        "total_customers": df["Customer_ID"].nunique(),
        "avg_order_value": df["Total_Amount"].mean(),
        "avg_rating": df["Rating"].mean()
    }
''')

# ---------------- src/rfm_model.py ----------------
w("src/rfm_model.py", r'''import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

def rfm_segmentation(df):
    snapshot_date = df["Date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("Customer_ID").agg({
        "Date": lambda x: (snapshot_date - x.max()).days,
        "Order_ID": "nunique",
        "Total_Amount": "sum"
    }).reset_index()
    rfm.columns = ["Customer_ID", "Recency", "Frequency", "Monetary"]
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[["Recency", "Frequency", "Monetary"]])
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm["Cluster"] = kmeans.fit_predict(rfm_scaled)
    cluster_map = {0: "At-Risk", 1: "Loyal", 2: "Champions", 3: "Lost"}
    rfm["Segment"] = rfm["Cluster"].map(cluster_map)
    return rfm
''')

# ---------------- src/forecast.py ----------------
w("src/forecast.py", r'''import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

def monthly_forecast(df, periods=3):
    monthly = df.groupby("Month")["Total_Amount"].sum().reset_index()
    monthly = monthly.sort_values("Month")
    monthly["Month_Index"] = np.arange(len(monthly))
    X = monthly[["Month_Index"]]
    y = monthly["Total_Amount"]
    model = LinearRegression().fit(X, y)
    future_idx = np.arange(len(monthly), len(monthly) + periods).reshape(-1, 1)
    future_pred = model.predict(future_idx)
    last_month = pd.to_datetime(monthly["Month"].iloc[-1])
    future_months = pd.date_range(last_month + pd.Timedelta(days=30), periods=periods, freq="ME").strftime("%Y-%m")
    result = pd.DataFrame({
        "Month": list(monthly["Month"]) + list(future_months),
        "Total_Amount": list(y) + list(future_pred),
        "Type": ["Actual"] * len(monthly) + ["Forecast"] * periods
    })
    rmse = np.sqrt(mean_squared_error(y, model.predict(X)))
    return result, rmse
''')

# ---------------- app/streamlit_app.py ----------------
w("app/streamlit_app.py", r'''import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.data_prep import load_data, kpi_summary
from src.rfm_model import rfm_segmentation
from src.forecast import monthly_forecast

st.set_page_config(page_title="E-Commerce Intelligence", page_icon="📊", layout="wide")

st.markdown("""
    <style>
    .block-container {padding-top: 1.5rem;}
    h1 {font-size: 2.2rem; color: #1f77b4;}
    .stMetric {background: #f8f9fa; padding: 1rem; border-radius: 10px; border: 1px solid #e9ecef;}
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def get_data():
    df = load_data()
    rfm = rfm_segmentation(df)
    forecast_df, rmse = monthly_forecast(df)
    return df, rfm, forecast_df, rmse

df, rfm, forecast_df, rmse = get_data()

st.title("📊 E-Commerce Sales Intelligence Dashboard")
st.caption("End-to-end analytics: KPIs, RFM customer segmentation, and revenue forecasting.")

menu = st.sidebar.radio("Navigate", ["Overview", "Customer Segmentation", "Sales Forecast", "Product Insights"])
kpis = kpi_summary(df)

if menu == "Overview":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Revenue", f"${kpis['total_revenue']:,.0f}")
    c2.metric("🧾 Total Orders", f"{kpis['total_orders']:,}")
    c3.metric("👥 Customers", f"{kpis['total_customers']:,}")
    c4.metric("🛒 Avg Order Value", f"${kpis['avg_order_value']:.2f}")
    st.divider()
    col1, col2 = st.columns(2)
    daily = df.groupby(df["Date"].dt.date)["Total_Amount"].sum().reset_index()
    fig1 = px.line(daily, x="Date", y="Total_Amount", title="Daily Revenue Trend")
    col1.plotly_chart(fig1, use_container_width=True)
    cat_sales = df.groupby("Category")["Total_Amount"].sum().reset_index().sort_values("Total_Amount", ascending=False)
    fig2 = px.bar(cat_sales, x="Category", y="Total_Amount", title="Revenue by Category", color="Category")
    col2.plotly_chart(fig2, use_container_width=True)
elif menu == "Customer Segmentation":
    st.subheader("👥 RFM Customer Segmentation")
    st.write("Customers are clustered by **Recency, Frequency, and Monetary** value using K-Means.")
    seg_counts = rfm["Segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Count"]
    fig1 = px.pie(seg_counts, names="Segment", values="Count", title="Customer Segment Distribution")
    st.plotly_chart(fig1, use_container_width=True)
    fig2 = px.scatter_3d(rfm, x="Recency", y="Frequency", z="Monetary", color="Segment", title="RFM 3D Clusters", height=600)
    st.plotly_chart(fig2, use_container_width=True)
    st.dataframe(rfm.sort_values("Monetary", ascending=False).head(20), use_container_width=True)
elif menu == "Sales Forecast":
    st.subheader("🔮 Sales Forecasting")
    st.write(f"Linear Regression model RMSE: **${rmse:,.2f}**")
    fig = px.line(forecast_df, x="Month", y="Total_Amount", color="Type", title="Monthly Revenue: Actual vs Forecast", markers=True)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(forecast_df.tail(6), use_container_width=True)
elif menu == "Product Insights":
    st.subheader("📦 Product Performance")
    col1, col2 = st.columns(2)
    top_prod = df.groupby("Product")["Total_Amount"].sum().nlargest(10).reset_index()
    fig1 = px.bar(top_prod, x="Product", y="Total_Amount", title="Top 10 Products by Revenue")
    col1.plotly_chart(fig1, use_container_width=True)
    pay = df.groupby("Payment_Mode")["Total_Amount"].sum().reset_index()
    fig2 = px.pie(pay, names="Payment_Mode", values="Total_Amount", title="Payment Mode Distribution")
    col2.plotly_chart(fig2, use_container_width=True)
''')

# ---------------- tests/test_basic.py ----------------
w("tests/test_basic.py", r"""import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data_prep import load_data, kpi_summary

def test_load_data():
    df = load_data()
    assert not df.empty
    assert "Total_Amount" in df.columns

def test_kpi_summary():
    df = load_data()
    kpis = kpi_summary(df)
    assert kpis["total_revenue"] > 0
    assert kpis["total_orders"] > 0
""")

# ---------------- README.md ----------------
w("README.md", r"""# 📊 E-Commerce Sales Intelligence Platform

End-to-end data analytics dashboard built with Python, Pandas, Scikit-Learn, Plotly, and Streamlit.

## Features
- Executive KPIs: Revenue, Orders, Customers, Avg Order Value
- Customer Segmentation: RFM analysis with K-Means clustering
- Sales Forecasting: Linear Regression for next 3 months revenue
- Product Insights: Top products, category performance, payment mix

## Quick Start
```bash
pip install -r requirements.txt
python generate_data.py
streamlit run app/streamlit_app.py