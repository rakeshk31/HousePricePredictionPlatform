
from pathlib import Path
import json

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

ARTIFACT_DIR = PROJECT_ROOT / "artifacts"

# Explicitly reviewed records, identified by city and street.
SUSPECTED_ANOMALIES = [
    {
        "city": "Kent",
        "street": "12005 SE 219th Ct",
        "reason": (
            "Extreme price per square foot and price relative "
            "to the city's distribution."
        )
    },
    {
        "city": "Seattle",
        "street": "5426 40th Ave W",
        "reason": (
            "Extreme price per square foot and price relative "
            "to the city's distribution."
        )
    }
]


def apply_outlier_policy():

    print("\nStarting outlier treatment...")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {INPUT_PATH}"
        )

    df = pd.read_csv(INPUT_PATH)

    original_count = len(df)

    excluded_records = []

    for anomaly in SUSPECTED_ANOMALIES:

        mask = (
            df["city"].eq(anomaly["city"]) &
            df["street"].eq(anomaly["street"])
        )

        matching_records = df.loc[mask].copy()

        if len(matching_records) != 1:
            raise ValueError(
                f"Expected exactly one matching record for "
                f"{anomaly['street']}, {anomaly['city']}; "
                f"found {len(matching_records)}."
            )

        record = matching_records.iloc[0].to_dict()

        record["exclusion_reason"] = anomaly["reason"]

        excluded_records.append(record)

        df = df.loc[~mask].copy()

    excluded_df = pd.DataFrame(excluded_records)

    final_count = len(df)

    # Save the modelling dataset separately.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    modelling_path = OUTPUT_DIR / "house_data_modeling.csv"

    df.to_csv(modelling_path, index=False)

    # Save the excluded records for auditability.
    excluded_path = (
        ARTIFACT_DIR / "outlier_review_excluded.csv"
    )

    excluded_df.to_csv(excluded_path, index=False)

    # Record the treatment decision.
    metadata = {
        "method": "Manual investigation-based exclusion",
        "original_cleaned_rows": original_count,
        "excluded_rows": len(excluded_df),
        "final_modeling_rows": final_count,
        "excluded_records": SUSPECTED_ANOMALIES,
        "reason": (
            "Two suspected price anomalies were excluded from "
            "the primary modelling dataset after city-level and "
            "price-per-square-foot investigation. Original and "
            "cleaned datasets were preserved."
        )
    }

    metadata_path = (
        ARTIFACT_DIR / "outlier_treatment_metadata.json"
    )

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\n========== OUTLIER TREATMENT SUMMARY ==========")

    print("Original cleaned rows:", original_count)
    print("Excluded records:", len(excluded_df))
    print("Final modelling rows:", final_count)

    print("\nExcluded properties:")

    print(
        excluded_df[
            ["city", "street", "price", "sqft_living"]
        ].to_string(index=False)
    )

    print("\nSaved modelling dataset:", modelling_path)
    print("Saved excluded records:", excluded_path)
    print("Saved treatment metadata:", metadata_path)

    print("\nOutlier treatment completed successfully.")


if __name__ == "__main__":
    apply_outlier_policy()
