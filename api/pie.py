from fastapi import APIRouter, Query
import pandas as pd

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]

@router.get("/pie-data")
def pie_data(
    temperature: float = Query(..., description="Temperature threshold"),
    start_date: str = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(None, description="End date in YYYY-MM-DD format"),
):
    df_range = filtered_df
    if start_date and end_date:
        mask = (filtered_df["Date.Full"] >= start_date) & (filtered_df["Date.Full"] <= end_date)
        df_range = filtered_df[mask]
    df_range["Data.Temperature.Avg Temp"] = pd.to_numeric(df_range["Data.Temperature.Avg Temp"], errors="coerce")
    day_avg = (
        df_range.groupby("Date.Full")["Data.Temperature.Avg Temp"]
        .mean()
        .reset_index()
    )
    above = (day_avg["Data.Temperature.Avg Temp"] > temperature).sum()
    below = (day_avg["Data.Temperature.Avg Temp"] <= temperature).sum()
    return {
        "above": int(above),
        "below": int(below),
        "threshold": temperature
    }
