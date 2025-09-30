from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from middleware.simple_cord_middleware import SimpleCordMiddleware

app = FastAPI()
app.add_middleware(SimpleCordMiddleware)

# Mount static directory for JS
app.mount("/static", StaticFiles(directory="static"), name="static")

# Import API routers
from api.page import router as page_router
from api.average import router as average_router
from api.export import router as export_router
from api.chart import router as chart_router
from api.pie import router as pie_router
from api.extremes import router as extremes_router
from api.upload import router as upload_router

app.include_router(page_router)
app.include_router(average_router)
app.include_router(export_router)
app.include_router(chart_router)
app.include_router(pie_router)
app.include_router(extremes_router)
app.include_router(upload_router)


@app.get("/", response_class=HTMLResponse)
def serve_ui():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()
    if start_date and end_date:
        # Always compare as datetime for robustness
        df_dates = pd.to_datetime(filtered_df["Date.Full"], errors="coerce")
        start = pd.to_datetime(start_date, errors="coerce")
        end = pd.to_datetime(end_date, errors="coerce")
        mask = (df_dates >= start) & (df_dates <= end)
        df_out = filtered_df[mask]
    return df_out.to_dict(orient="records")


