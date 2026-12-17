import pandas as pd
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