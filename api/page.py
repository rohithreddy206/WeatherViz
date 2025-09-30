from fastapi import APIRouter, Query
import pandas as pd
import threading

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]
df_lock = threading.Lock()

@router.get("/page")
def read_page(
    start_date: str = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(None, description="End date in YYYY-MM-DD format"),
):
    df_out = filtered_df
    if start_date and end_date:
        df_dates = pd.to_datetime(filtered_df["Date.Full"], errors="coerce")
        start = pd.to_datetime(start_date, errors="coerce")
        end = pd.to_datetime(end_date, errors="coerce")
        mask = (df_dates >= start) & (df_dates <= end)
        df_out = filtered_df[mask]
    return df_out.to_dict(orient="records")
