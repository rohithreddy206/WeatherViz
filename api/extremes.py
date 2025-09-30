from fastapi import APIRouter
import pandas as pd

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]

@router.get("/extremes")
def extremes():
    df_temp = filtered_df.copy()
    df_temp["Data.Temperature.Avg Temp"] = pd.to_numeric(df_temp["Data.Temperature.Avg Temp"], errors="coerce")
    df_temp["Date.Full"] = pd.to_datetime(df_temp["Date.Full"], errors="coerce")

    day_avg = (
        df_temp.groupby("Date.Full")["Data.Temperature.Avg Temp"]
        .mean()
        .reset_index()
    )
    hottest_day_row = day_avg.loc[day_avg["Data.Temperature.Avg Temp"].idxmax()]
    coldest_day_row = day_avg.loc[day_avg["Data.Temperature.Avg Temp"].idxmin()]

    df_temp["month"] = df_temp["Date.Full"].dt.to_period("M")
    month_avg = (
        df_temp.groupby("month")["Data.Temperature.Avg Temp"]
        .mean()
        .reset_index()
    )
    hottest_month_row = month_avg.loc[month_avg["Data.Temperature.Avg Temp"].idxmax()]
    coldest_month_row = month_avg.loc[month_avg["Data.Temperature.Avg Temp"].idxmin()]

    return {
        "hottest_day": {
            "date": str(hottest_day_row["Date.Full"].date()),
            "avg_temp": hottest_day_row["Data.Temperature.Avg Temp"]
        },
        "coldest_day": {
            "date": str(coldest_day_row["Date.Full"].date()),
            "avg_temp": coldest_day_row["Data.Temperature.Avg Temp"]
        },
        "hottest_month": {
            "month": str(hottest_month_row["month"]),
            "avg_temp": hottest_month_row["Data.Temperature.Avg Temp"]
        },
        "coldest_month": {
            "month": str(coldest_month_row["month"]),
            "avg_temp": coldest_month_row["Data.Temperature.Avg Temp"]
        }
    }
