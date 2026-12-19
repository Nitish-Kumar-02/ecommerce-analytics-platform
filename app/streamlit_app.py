import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# ====================== PAGE CONFIG ======================
st.set_page_config(
    page_title="E-Commerce Sales Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ====================== CSS ======================
st.markdown(
    """
    <style>
    .stApp { background-color: #ffffff; color: #000000; }
    .block-container { background-color: #ffffff; color: #000000; padding: 2rem 1rem; }
    h1, h2, h3, h4, h5, h6 { color: #000000 !important; font-weight: 700; }
    p, span, div, label, .stMarkdown, .stCaption { color: #000000 !important; }
    .stMetric label, .stMetricValue { color: #000000 !important; }

    .banner {
        background-color: #ffffff;
        border: 2px solid #cbd5e1;
        border-left: 8px solid #2563eb;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 2rem;
    }
    .banner h1 { color: #000000 !important; margin: 0; font-size: 2rem; }
    .banner p { color: #000000 !important; margin: 0.4rem 0 0 0; font-size: 1rem; }

    .kpi-card {
        background-color: #ffffff;
        border: 2px solid #cbd5e1;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .kpi-val { font-size: 1.5rem; font-weight: 800; color: #000000; }
    .kpi-lab { font-size: 0.9rem; color: #000000; margin-top: 0.25rem; font-weight: 700; }

    .section-title {
        background-color: #2563eb;
        color: #ffffff !important;
        font-size: 1.2rem;
        font-weight: 700;
        padding: 0.6rem 1rem;
        border-radius: 6px;
        margin-top: 2rem;
        margin-bottom: 1rem;
        display: inline-block;
    }

    .stButton>button {
        background-color: #f8fafc;
        color: #000000 !important;
        border: 2px solid #94a3b8;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 700;
    }
    .stButton>button:hover {
        background-color: #e2e8f0;
        color: #000000 !important;
        border-color: #64748b;
    }

    .stDataFrame, .stDataEditor {
        background-color: #ffffff !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 6px !important;
    }
    .stDataEditor [data-baseweb="cell"] {
        background-color: #ffffff !important;
        color: #000000 !important;
        border-bottom: 1px solid #cbd5e1 !important;
    }
    .stDataEditor [data-baseweb="header"] {
        background-color: #f1f5f9 !important;
        color: #000000 !important;
        font-weight: 700 !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #f8fafc;
        border-right: 2px solid #cbd5e1;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label {
        color: #000000 !important;
    }

    .footer {
        background-color: #ffffff;
        border-top: 2px solid #cbd5e1;
        color: #000000;
        padding: 1rem;
        text-align: center;
        margin-top: 2rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ====================== HEADER ======================
st.markdown(
    """
    <div class="banner">
        <h1>📊 E-Commerce Sales Intelligence Platform</h1>
        <p>Self-contained data analytics app — works locally and on Streamlit Cloud</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ====================== GENERATE DATA INTERNALLY (NO CSV NEEDED) ======================
@st.cache_data
def load_data():
    np.random.seed(42)
    n_rows = 1000
    categories = ["Electronics", "Clothing", "Home & Kitchen", "Sports", "Books"]
    products = {
        "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet"],
        "Clothing": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress"],
        "Home & Kitchen": ["Blender", "Cookware Set", "Lamp", "Pillow", "Towel"],
        "Sports": ["Yoga Mat", "Dumbbells", "Treadmill", "Basketball", "Tennis Racket"],
        "Books": ["Novel", "Textbook", "Cookbook", "Biography", "Magazine"],
    }
    rows = []
    for i in range(n_rows):
        cat = np.random.choice(categories)
        prod = np.random.choice(products[cat])
        qty = int(np.random.randint(1, 5))
        price = round(float(np.random.uniform(10, 500)), 2)
        random_date = datetime.now() - timedelta(days=int(np.random.randint(0, 365)))
        rows.append(
            {
                "Order_ID": f"ORD-{i+1:05d}",
                "Date": random_date,
                "Customer_ID": f"CUST-{int(np.random.randint(1000, 9999))}",
                "Category": cat,
                "Product": prod,
                "Quantity": qty,
                "Unit_Price": price,
                "Total_Amount": round(qty * price, 2),
                "Payment_Method": np.random.choice(["Credit Card", "PayPal", "UPI", "Cash on Delivery"]),
                "Status": np.random.choice(["Delivered", "Processing", "Shipped", "Cancelled"], p=[0.70, 0.15, 0.10, 0.05]),
                "Rating": int(np.random.randint(1, 6)),
            }
        )
    return pd.DataFrame(rows)

df = load_data()

# ====================== SIDEBAR ======================
st.sidebar.title("🔧 Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Editable Data", "Analytics"])
st.sidebar.markdown("---")
st.sidebar.markdown("**Built by:** Nitish Kumar")
st.sidebar.markdown("**Email:** heyitsnitish001@gmail.com")

# ====================== KPI CARDS ======================
total_revenue = df["Total_Amount"].sum()
total_orders = len(df)
total_customers = df["Customer_ID"].nunique()
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">₹{total_revenue:,.0f}</div><div class="kpi-lab">Total Revenue</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">{total_orders:,}</div><div class="kpi-lab">Total Orders</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">{total_customers:,}</div><div class="kpi-lab">Unique Customers</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">₹{avg_order_value:,.2f}</div><div class="kpi-lab">Avg Order Value</div></div>', unsafe_allow_html=True)

# ====================== PAGES ======================
if page == "Dashboard":
    st.markdown('<div class="section-title">📈 Monthly Revenue Trend</div>', unsafe_allow_html=True)

    df_plot = df.copy()
    df_plot["Date"] = pd.to_datetime(df_plot["Date"])
    monthly = (
        df_plot.groupby(df_plot["Date"].dt.to_period("M"))["Total_Amount"]
        .sum()
        .reset_index()
    )
    monthly["Date"] = monthly["Date"].astype(str)

    fig_line = px.line(monthly, x="Date", y="Total_Amount", title="Monthly Revenue Trend", markers=True)
    fig_line.update_traces(line_color="#2563eb", line_width=3)
    fig_line.update_layout(template="plotly_white", font_color="#000000", title_font_color="#000000")
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown('<div class="section-title">📊 Revenue by Category</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        cat_sales = df.groupby("Category")["Total_Amount"].sum().reset_index().sort_values("Total_Amount", ascending=False)
        fig_bar = px.bar(cat_sales, x="Category", y="Total_Amount", title="Revenue by Category", color="Category",
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_bar.update_layout(template="plotly_white", font_color="#000000", title_font_color="#000000")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">📦 Order Status Distribution</div>', unsafe_allow_html=True)
        status_counts = df["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig_pie = px.pie(status_counts, names="Status", values="Count", title="Order Status Distribution",
                         color_discrete_sequence=px.colors.qualitative.Set2)
        fig_pie.update_layout(template="plotly_white", font_color="#000000", title_font_color="#000000")
        st.plotly_chart(fig_pie, use_container_width=True)

elif page == "Editable Data":
    st.markdown('<div class="section-title">✏️ Manage & Edit Data</div>', unsafe_allow_html=True)
    st.info("💡 Double-click any cell to edit. Use the + / - buttons on the table edges to add or delete rows.")

    edited_df = st.data_editor(
        df,
        use_container_width=True,
        num_rows="dynamic",
        column_config={
            "Order_ID": st.column_config.TextColumn("Order ID", disabled=True),
            "Date": st.column_config.DateColumn("Date"),
            "Category": st.column_config.TextColumn("Category"),
            "Product": st.column_config.TextColumn("Product"),
            "Quantity": st.column_config.NumberColumn("Quantity", min_value=0, step=1),
            "Unit_Price": st.column_config.NumberColumn("Unit Price", format="₹%.2f", min_value=0.0),
            "Total_Amount": st.column_config.NumberColumn("Total Amount", format="₹%.2f", min_value=0.0),
            "Payment_Method": st.column_config.TextColumn("Payment Method"),
            "Status": st.column_config.TextColumn("Status"),
            "Rating": st.column_config.NumberColumn("Rating", min_value=1, max_value=5, step=1),
            "Customer_ID": st.column_config.TextColumn("Customer ID"),
        },
        hide_index=True,
    )

    st.markdown('<div class="section-title">📥 Download Edited Data</div>', unsafe_allow_html=True)
    csv = edited_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download Edited Data (CSV)",
        data=csv,
        file_name="edited_ecommerce_data.csv",
        mime="text/csv",
        use_container_width=True,
    )

    d1, d2 = st.columns(2)
    with d1:
        st.metric("Rows", len(edited_df))
    with d2:
        st.metric("Columns", len(edited_df.columns))

elif page == "Analytics":
    st.markdown('<div class="section-title">💳 Revenue by Payment Method</div>', unsafe_allow_html=True)

    pay = df.groupby("Payment_Method")["Total_Amount"].sum().reset_index().sort_values("Total_Amount", ascending=False)
    fig_pay = px.bar(pay, x="Payment_Method", y="Total_Amount", title="Revenue by Payment Method",
                     color_discrete_sequence=["#2563eb"])
    fig_pay.update_layout(template="plotly_white", font_color="#000000", title_font_color="#000000")
    st.plotly_chart(fig_pay, use_container_width=True)

    st.markdown('<div class="section-title">🏆 Top 10 Products by Revenue</div>', unsafe_allow_html=True)

    top_prod = (
        df.groupby("Product")["Total_Amount"]
        .sum()
        .reset_index()
        .sort_values("Total_Amount", ascending=False)
        .head(10)
    )
    fig_top = px.bar(top_prod, x="Total_Amount", y="Product", orientation="h", title="Top 10 Products by Revenue",
                     color_discrete_sequence=["#10b981"])
    fig_top.update_layout(template="plotly_white", font_color="#000000", title_font_color="#000000")
    st.plotly_chart(fig_top, use_container_width=True)

# ====================== FOOTER ======================
st.markdown(
    """
    <div class="footer">
        E-Commerce Sales Intelligence Platform · Built with Streamlit · Portfolio Project
    </div>
    """,
    unsafe_allow_html=True,
)
