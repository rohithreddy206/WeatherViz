from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import StreamingResponse
import pandas as pd
import io

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]

@router.get("/export")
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
