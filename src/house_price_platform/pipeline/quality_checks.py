import pandas as pd

from house_price_platform.pipeline.ingestion import load_raw_dataset


def run_quality_checks():
    df = load_raw_dataset()

    print("\n========== DATA QUALITY INVESTIGATION ==========")

    # 1. Price validation
    print("\n1. Price validation")
    print("Zero or negative prices:", (df["price"] <= 0).sum())

    # 2. Property characteristics
    print("\n2. Property characteristics")
    print("Zero bedrooms:", (df["bedrooms"] == 0).sum())
    print("Zero bathrooms:", (df["bathrooms"] == 0).sum())

    # 3. Renovation information
    print("\n3. Renovation information")
    print("Never renovated (year = 0):",
          (df["yr_renovated"] == 0).sum())

    # 4. Date validation
    print("\n4. Date validation")
    parsed_dates = pd.to_datetime(df["date"], errors="coerce")
    print("Invalid dates:", parsed_dates.isna().sum())

    # 5. Potential outliers
    print("\n5. Potential outliers")

    for column in ["price", "sqft_living", "sqft_lot"]:
        print(f"\n{column}")
        print("99th percentile:", df[column].quantile(0.99))
        print("99.5th percentile:", df[column].quantile(0.995))
        print("Maximum:", df[column].max())

    # 6. Categorical distribution
    print("\n6. Categorical distributions")

    for column in ["city", "statezip", "country"]:
        print(f"\n{column}: {df[column].nunique()} unique values")
        print(df[column].value_counts().head(10).to_string())

    print("\nQuality investigation completed.")


if __name__ == "__main__":
    run_quality_checks()