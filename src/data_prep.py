import pandas as pd

def load_data(path="data/raw/ecommerce_data.csv"):
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Total_Amount"] = pd.to_numeric(df["Total_Amount"], errors="coerce")
    df = df.dropna(subset=["Total_Amount", "Customer_ID"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    return df

def kpi_summary(df):
    return {
        "total_revenue": df["Total_Amount"].sum(),
        "total_orders": df["Order_ID"].nunique(),
        "total_customers": df["Customer_ID"].nunique(),
        "avg_order_value": df["Total_Amount"].mean(),
        "avg_rating": df["Rating"].mean()
    }