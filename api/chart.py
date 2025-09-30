from fastapi import APIRouter, Query, HTTPException
import pandas as pd

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]

@router.get("/chart-data")
def chart_data(
    start_date: str = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(None, description="End date in YYYY-MM-DD format"),
):
    if not start_date or not end_date:
        raise HTTPException(
            status_code=400,
            detail="Both start_date and end_date query parameters are required.",
        )
    mask = (filtered_df["Date.Full"] >= start_date) & (filtered_df["Date.Full"] <= end_date)
    df_range = filtered_df[mask]
    df_range["Data.Temperature.Avg Temp"] = pd.to_numeric(df_range["Data.Temperature.Avg Temp"], errors="coerce")
    chart = (
        df_range.groupby("Date.Full")["Data.Temperature.Avg Temp"]
        .mean()
        .reset_index()
        .sort_values("Date.Full")
    )
    return chart.to_dict(orient="records")
