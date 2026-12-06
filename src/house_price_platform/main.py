from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
from house_price_platform.api.routes.predictions import router as prediction_router
from house_price_platform.api.routes.monitoring import router as monitoring_router
from house_price_platform.api.routes.history import router as history_router
from house_price_platform.api.routes.events import router as events_router
from house_price_platform.api.routes.eda import router as eda_router
from house_price_platform.api.routes.cloud import router as cloud_router
# Create the FastAPI application instance
app = FastAPI(
    title="House Price Prediction Platform",
    description="Cloud DataOps and REST API Platform",
    version="0.1.0"
)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(FRONTEND_DIR / "index.html")


app.include_router(prediction_router)
app.include_router(monitoring_router)
app.include_router(history_router)
app.include_router(events_router)
app.include_router(eda_router)
app.include_router(cloud_router)
# First API endpoint: Health Check
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": "House Price Prediction Platform"
    }


@app.get("/api/houses/{house_id}", tags=["Houses"])
def get_house(house_id: int):
    return {
        "house_id": house_id,
        "message": f"House details requested for ID {house_id}"
    }