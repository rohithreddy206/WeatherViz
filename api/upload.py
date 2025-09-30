from fastapi import APIRouter, File, UploadFile, HTTPException
import pandas as pd
import io
import threading

router = APIRouter()
df = pd.read_csv("weather.csv")
filtered_df = df[["Date.Full", "Station.City", "Data.Temperature.Avg Temp"]]
df_lock = threading.Lock()

@router.post("/upload-csv")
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
