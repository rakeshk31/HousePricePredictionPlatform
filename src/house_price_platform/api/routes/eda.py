
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/api/eda", tags=["EDA Visualizations"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
EDA_DIRECTORY = PROJECT_ROOT / "artifacts" / "eda"

# Only expose the charts intended for the dashboard.
EDA_CHARTS = [
    {
        "filename": "price_distribution.png",
        "title": "House Price Distribution",
        "category": "Univariate Analysis",
        "description": "Distribution of house prices in the modelling dataset."
    },
    {
        "filename": "bedrooms_distribution.png",
        "title": "Bedroom Distribution",
        "category": "Univariate Analysis",
        "description": "Distribution of bedroom counts."
    },
    {
        "filename": "bathrooms_distribution.png",
        "title": "Bathroom Distribution",
        "category": "Univariate Analysis",
        "description": "Distribution of bathroom counts."
    },
    {
        "filename": "sqft_living_distribution.png",
        "title": "Living Area Distribution",
        "category": "Univariate Analysis",
        "description": "Distribution of property living areas."
    },
    {
        "filename": "price_boxplot.png",
        "title": "House Price Outliers",
        "category": "Outlier Analysis",
        "description": "Boxplot showing the spread and potential outliers in house prices."
    },
    {
        "filename": "sqft_living_boxplot.png",
        "title": "Living Area Outliers",
        "category": "Outlier Analysis",
        "description": "Boxplot showing potential outliers in living area."
    },
    {
        "filename": "price_vs_sqft_living.png",
        "title": "Price vs Living Area",
        "category": "Bivariate Analysis",
        "description": "Relationship between living area and house price."
    },
    {
        "filename": "price_vs_bedrooms.png",
        "title": "Price vs Bedrooms",
        "category": "Bivariate Analysis",
        "description": "Relationship between bedroom count and house price."
    },
    {
        "filename": "price_vs_bathrooms.png",
        "title": "Price vs Bathrooms",
        "category": "Bivariate Analysis",
        "description": "Relationship between bathroom count and house price."
    },
    {
        "filename": "price_vs_sqft_lot.png",
        "title": "Price vs Lot Area",
        "category": "Bivariate Analysis",
        "description": "Relationship between lot area and house price."
    },
    {
        "filename": "correlation_heatmap.png",
        "title": "Feature Correlation Heatmap",
        "category": "Advanced Analysis",
        "description": "Correlation matrix showing relationships among numeric features."
    },
    {
        "filename": "feature_importance.png",
        "title": "Feature Importance",
        "category": "Advanced Analysis",
        "description": "Random Forest feature importance analysis."
    },
    {
        "filename": "city_average_price.png",
        "title": "Average Price by City",
        "category": "Advanced Analysis",
        "description": "Comparison of average house prices across cities."
    },
    {
        "filename": "statezip_average_price.png",
        "title": "Average Price by ZIP Code",
        "category": "Advanced Analysis",
        "description": "Comparison of average house prices across ZIP codes."
    },
    {
        "filename": "price_by_property_age_group.png",
        "title": "Price by Property Age",
        "category": "Advanced Analysis",
        "description": "House price comparison across property age groups."
    }
]

CHART_LOOKUP = {
    chart["filename"]: chart
    for chart in EDA_CHARTS
}


@router.get("/charts", summary="List available EDA charts")
def get_eda_charts():
    available_charts = []

    for chart in EDA_CHARTS:
        chart_path = EDA_DIRECTORY / chart["filename"]

        if chart_path.is_file():
            available_charts.append({
                **chart,
                "url": f"/api/eda/charts/{chart['filename']}"
            })

    return {
        "total_charts": len(available_charts),
        "charts": available_charts
    }


@router.get("/charts/{filename}", summary="Retrieve an EDA chart")
def get_eda_chart(filename: str):
    if filename not in CHART_LOOKUP:
        raise HTTPException(
            status_code=404,
            detail="EDA chart not found."
        )

    chart_path = EDA_DIRECTORY / filename

    if not chart_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="EDA chart file is not available."
        )

    return FileResponse(
    path=chart_path,
    media_type="image/png",
    headers={"Content-Disposition": "inline"}
)
