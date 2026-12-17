import streamlit as st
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