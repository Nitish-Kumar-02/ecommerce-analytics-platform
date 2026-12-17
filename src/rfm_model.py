import pandas as pd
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