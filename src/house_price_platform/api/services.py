import json
from pathlib import Path

import pandas as pd


# Resolve the project root dynamically
PROJECT_ROOT = Path(__file__).resolve().parents[3]

ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
DATA_DIR = PROJECT_ROOT / "data"

MODEL_METRICS_FILE = ARTIFACTS_DIR / "model_metrics.json"
PREPROCESSING_METADATA_FILE = ARTIFACTS_DIR / "preprocessing_metadata.json"
OUTLIER_METADATA_FILE = ARTIFACTS_DIR / "outlier_treatment_metadata.json"

RAW_DATA_FILE = DATA_DIR / "raw" / "house_data.csv"
CLEANED_DATA_FILE = DATA_DIR / "processed" / "house_data_cleaned.csv"
MODELING_DATA_FILE = DATA_DIR / "processed" / "house_data_modeling.csv"


def read_json_file(file_path: Path) -> dict:
    """Read a JSON artifact and return its contents."""
    if not file_path.exists():
        raise FileNotFoundError(f"Required artifact not found: {file_path.name}")

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_application_details() -> dict:
    """Return application metadata."""
    return {
        "application_name": "House Price Prediction Platform",
        "version": "0.1.0",
        "description": "Cloud DataOps and REST API Platform",
        "api_framework": "FastAPI",
        "orchestration": "Prefect",
        "machine_learning": ["Linear Regression", "Random Forest"],
        "prediction_target": "price",
        "currency": "USD",
    }


def get_dataset_summary() -> dict:
    """Return actual dataset statistics from persisted files."""
    if not MODELING_DATA_FILE.exists():
        raise FileNotFoundError("Modelling dataset not found.")

    df = pd.read_csv(MODELING_DATA_FILE)

    preprocessing = read_json_file(PREPROCESSING_METADATA_FILE)
    outlier_metadata = read_json_file(OUTLIER_METADATA_FILE)

    return {
        "source_dataset": "Kaggle HouseData",
        "raw_rows": preprocessing["initial_rows"],
        "cleaned_rows": preprocessing["final_rows"],
        "modeling_rows": len(df),
        "duplicates_removed": preprocessing["duplicate_rows_removed"],
        "invalid_price_rows_removed": preprocessing["invalid_price_rows_removed"],
        "invalid_property_rows_removed": preprocessing["invalid_property_rows_removed"],
        "suspected_anomalies_excluded": outlier_metadata["excluded_rows"],
        "feature_count": len(df.columns) - 1,
        "total_columns": len(df.columns),
        "target_variable": "price",
        "columns": df.columns.tolist(),
    }


def get_model_metrics() -> dict:
    """Return actual model evaluation results."""
    return read_json_file(MODEL_METRICS_FILE)


def get_pipeline_status() -> dict:
    """Report persisted pipeline artifact availability."""
    required_artifacts = {
        "model_metrics": MODEL_METRICS_FILE,
        "preprocessing_metadata": PREPROCESSING_METADATA_FILE,
        "outlier_metadata": OUTLIER_METADATA_FILE,
        "cleaned_dataset": CLEANED_DATA_FILE,
        "modeling_dataset": MODELING_DATA_FILE,
    }

    artifact_status = {
        name: {
            "available": path.exists(),
            "last_modified": (
                pd.Timestamp(path.stat().st_mtime, unit="s").isoformat()
                if path.exists()
                else None
            ),
        }
        for name, path in required_artifacts.items()
    }

    all_available = all(
        item["available"] for item in artifact_status.values()
    )

    return {
        "status": "artifacts_available" if all_available else "artifacts_incomplete",
        "pipeline_artifacts": artifact_status,
    }