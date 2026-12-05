
from pathlib import Path

import json
import pandas as pd

from house_price_platform.pipeline.ingestion import load_raw_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[3]

PROCESSED_DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"
)

METADATA_PATH = (
    PROJECT_ROOT / "artifacts" / "preprocessing_metadata.json"
)


def clean_dataset(df: pd.DataFrame):
    """
    Apply initial data-quality cleaning and feature engineering.
    The original DataFrame is never modified.
    """

    cleaned_df = df.copy()

    initial_rows = len(cleaned_df)

    # 1. Remove duplicate records
    duplicate_count = int(cleaned_df.duplicated().sum())
    cleaned_df = cleaned_df.drop_duplicates()

    # 2. Remove invalid target values
    invalid_price_count = int(
        (cleaned_df["price"] <= 0).sum()
    )

    cleaned_df = cleaned_df[
        cleaned_df["price"] > 0
    ].copy()

    # 3. Remove records with both bedrooms and bathrooms equal to zero
    invalid_property_count = int(
        (
            (cleaned_df["bedrooms"] == 0)
            & (cleaned_df["bathrooms"] == 0)
        ).sum()
    )

    cleaned_df = cleaned_df[
        ~(
            (cleaned_df["bedrooms"] == 0)
            & (cleaned_df["bathrooms"] == 0)
        )
    ].copy()

    # 4. Convert date to datetime
    cleaned_df["date"] = pd.to_datetime(
        cleaned_df["date"],
        errors="coerce"
    )

    # 5. Derive renovation indicator
    cleaned_df["is_renovated"] = (
        cleaned_df["yr_renovated"] > 0
    ).astype(int)

    # 6. Derive property age
    cleaned_df["property_age"] = (
        cleaned_df["date"].dt.year
        - cleaned_df["yr_built"]
    )

    # 7. Derive living-area composition
    cleaned_df["basement_ratio"] = (
        cleaned_df["sqft_basement"]
        / cleaned_df["sqft_living"].replace(0, pd.NA)
    )

    cleaned_df["basement_ratio"] = (
        cleaned_df["basement_ratio"].fillna(0)
    )

    # 8. Remove constant country column
    cleaned_df = cleaned_df.drop(columns=["country"])

    # Reset index
    cleaned_df = cleaned_df.reset_index(drop=True)

    metadata = {
        "initial_rows": initial_rows,
        "duplicate_rows_removed": duplicate_count,
        "invalid_price_rows_removed": invalid_price_count,
        "invalid_property_rows_removed": invalid_property_count,
        "final_rows": len(cleaned_df),
        "rows_removed": initial_rows - len(cleaned_df),
        "final_columns": list(cleaned_df.columns),
    }

    return cleaned_df, metadata


def run_preprocessing():

    print("\nStarting preprocessing...")

    raw_df = load_raw_dataset()

    cleaned_df, metadata = clean_dataset(raw_df)

    # Create output directories if required
    PROCESSED_DATA_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    METADATA_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save cleaned dataset
    cleaned_df.to_csv(
        PROCESSED_DATA_PATH,
        index=False
    )

    # Save processing metadata
    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, default=str)

    print("\n========== PREPROCESSING SUMMARY ==========")

    for key, value in metadata.items():
        print(f"{key}: {value}")

    print(f"\nCleaned dataset saved: {PROCESSED_DATA_PATH}")
    print(f"Metadata saved: {METADATA_PATH}")

    print("\nPreprocessing completed successfully.")

    return cleaned_df, metadata


if __name__ == "__main__":
    run_preprocessing()
