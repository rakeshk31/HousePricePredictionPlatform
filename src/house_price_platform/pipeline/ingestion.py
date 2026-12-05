
from pathlib import Path

import pandas as pd


# Resolve the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Location of the original dataset
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "house_data.csv"


def load_raw_dataset() -> pd.DataFrame:
    """
    Load the original HouseData CSV without modifying its contents.
    """

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {RAW_DATA_PATH}"
        )

    df = pd.read_csv(RAW_DATA_PATH)

    if df.empty:
        raise ValueError("The dataset is empty.")

    return df


def generate_dataset_profile(df: pd.DataFrame) -> dict:
    """
    Generate a basic data quality and structure profile.
    """

    profile = {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
        "columns": list(df.columns),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "missing_values": {
            column: int(count)
            for column, count in df.isnull().sum().items()
        },
        "total_missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": df.describe().to_dict()
    }

    return profile


def run_ingestion():
    """
    Execute the ingestion and profiling process.
    """

    print("Starting HouseData ingestion...")

    df = load_raw_dataset()

    profile = generate_dataset_profile(df)

    print("\n========== DATASET PROFILE ==========")
    print(f"Rows: {profile['row_count']}")
    print(f"Columns: {profile['column_count']}")
    print(f"Duplicate rows: {profile['duplicate_rows']}")
    print(
        f"Total missing values: "
        f"{profile['total_missing_values']}"
    )

    print("\nColumn names:")
    for column in profile["columns"]:
        print(f"- {column}")

    print("\nData types:")
    for column, dtype in profile["data_types"].items():
        print(f"{column}: {dtype}")

    print("\nMissing values by column:")
    for column, count in profile["missing_values"].items():
        print(f"{column}: {count}")

    print("\nNumeric summary:")
    print(df.describe().to_string())

    print("\nTarget variable check:")
    if "price" in df.columns:
        print("Found target variable: price")
    else:
        print("WARNING: 'price' column not found.")
        print("Review the dataset columns before proceeding.")

    print("\nIngestion completed successfully.")

    return df, profile


if __name__ == "__main__":
    run_ingestion()
