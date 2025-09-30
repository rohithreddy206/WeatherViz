from fastapi import FastAPI, Query, HTTPException, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
from middleware.simple_cord_middleware import SimpleCordMiddleware
import pandas as pd
import io
import threading

df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]


app = FastAPI()
app.add_middleware(SimpleCordMiddleware)

# Mount static directory for JS
app.mount("/static", StaticFiles(directory="static"), name="static")

df_lock = threading.Lock()  # To avoid race conditions on df


@app.get("/", response_class=HTMLResponse)
def serve_ui():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.get("/page")
def read_page(
    start_date: str = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(None, description="End date in YYYY-MM-DD format"),
):
    df_out = filtered_df
    if start_date and end_date:
        # Always compare as datetime for robustness
        df_dates = pd.to_datetime(filtered_df["Date.Full"], errors="coerce")
        start = pd.to_datetime(start_date, errors="coerce")
        end = pd.to_datetime(end_date, errors="coerce")
        mask = (df_dates >= start) & (df_dates <= end)
        df_out = filtered_df[mask]
    return df_out.to_dict(orient="records")


@app.get("/average-temperature")
def average_temperature(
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
    avg_temp = df_range["Data.Temperature.Avg Temp"].mean()
    return {
        "start_date": start_date,
        "end_date": end_date,
        "average_temperature": avg_temp
    }


@app.get("/export")
def export_csv(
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
    output = io.StringIO()
    df_range.to_csv(output, index=False)
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=weather_{start_date}_to_{end_date}.csv"}
    )


@app.get("/chart-data")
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


@app.get("/pie-data")
def pie_data(
    temperature: float = Query(..., description="Temperature threshold"),
    start_date: str = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(None, description="End date in YYYY-MM-DD format"),
):
    # Filter by date range if provided
    df_range = filtered_df
    if start_date and end_date:
        mask = (filtered_df["Date.Full"] >= start_date) & (filtered_df["Date.Full"] <= end_date)
        df_range = filtered_df[mask]
    # Ensure temperature is numeric
    df_range["Data.Temperature.Avg Temp"] = pd.to_numeric(df_range["Data.Temperature.Avg Temp"], errors="coerce")
    # Group by date and compute average temperature per day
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


@app.get("/extremes")
def extremes():
    df_temp = filtered_df.copy()
    df_temp["Data.Temperature.Avg Temp"] = pd.to_numeric(df_temp["Data.Temperature.Avg Temp"], errors="coerce")
    df_temp["Date.Full"] = pd.to_datetime(df_temp["Date.Full"], errors="coerce")

    # Hottest and coldest day
    day_avg = (
        df_temp.groupby("Date.Full")["Data.Temperature.Avg Temp"]
        .mean()
        .reset_index()
    )
    hottest_day_row = day_avg.loc[day_avg["Data.Temperature.Avg Temp"].idxmax()]
    coldest_day_row = day_avg.loc[day_avg["Data.Temperature.Avg Temp"].idxmin()]

    # Hottest and coldest month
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


@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    content = await file.read()
    try:
        new_df = pd.read_csv(io.StringIO(content.decode("utf-8")))
        required_cols = {"Date.Full", "Station.City", "Data.Temperature.Avg Temp"}
        if not required_cols.issubset(set(new_df.columns)):
            raise HTTPException(status_code=400, detail="CSV missing required columns.")
        global df, filtered_df
        with df_lock:
            df = new_df
            filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]
        return {"detail": "CSV uploaded and data updated successfully."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV file: {e}")
