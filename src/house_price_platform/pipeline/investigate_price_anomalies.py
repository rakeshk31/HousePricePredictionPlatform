
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "house_data.csv"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "house_data_cleaned.csv"


def investigate_price_anomalies():

    raw_df = pd.read_csv(RAW_DATA_PATH)
    clean_df = pd.read_csv(CLEAN_DATA_PATH)

    # Inspect the highest-priced records in the original dataset
    extreme = raw_df.nlargest(10, "price").copy()

    extreme["price_per_sqft"] = (
        extreme["price"] / extreme["sqft_living"]
    )

    columns = [
        "date",
        "price",
        "price_per_sqft",
        "bedrooms",
        "bathrooms",
        "sqft_living",
        "sqft_lot",
        "yr_built",
        "yr_renovated",
        "street",
        "city",
        "statezip",
        "country",
    ]

    print("\n========== TOP 10 ORIGINAL PRICE RECORDS ==========")
    print(extreme[columns].to_string(index=False))

    # Compare the two most suspicious records with their city distributions
    print("\n========== CITY PRICE COMPARISON ==========")

    for city in ["Kent", "Seattle"]:

        city_data = clean_df[clean_df["city"] == city]

        print(f"\nCity: {city}")
        print("Property count:", len(city_data))
        print("Median price:", city_data["price"].median())
        print("99th percentile:", city_data["price"].quantile(0.99))
        print("Maximum price:", city_data["price"].max())

    # Compare price per square foot
    clean_df["price_per_sqft"] = (
        clean_df["price"] / clean_df["sqft_living"]
    )

    print("\n========== PRICE PER SQUARE FOOT ==========")

    print(
        clean_df["price_per_sqft"].describe(
            percentiles=[0.50, 0.90, 0.95, 0.99, 0.995]
        ).to_string()
    )

    print("\nInvestigation completed.")


if __name__ == "__main__":
    investigate_price_anomalies()
