
from fastapi import FastAPI

# Create the FastAPI application instance
app = FastAPI(
    title="House Price Prediction Platform",
    description="Cloud DataOps and REST API Platform",
    version="0.1.0"
)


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