from house_price_platform.pipeline.ingestion import load_raw_dataset


def inspect_anomalies():
    df = load_raw_dataset()

    print("\n========== ZERO OR NEGATIVE PRICE RECORDS ==========")

    invalid_price = df[df["price"] <= 0]

    print(f"Count: {len(invalid_price)}")
    print(invalid_price[
        ["price", "bedrooms", "bathrooms", "sqft_living", "city"]
    ].to_string(index=False))

    print("\n========== ZERO BEDROOM RECORDS ==========")

    zero_bedrooms = df[df["bedrooms"] == 0]

    print(zero_bedrooms[
        ["price", "bedrooms", "bathrooms", "sqft_living", "city"]
    ].to_string(index=False))

    print("\n========== ZERO BATHROOM RECORDS ==========")

    zero_bathrooms = df[df["bathrooms"] == 0]

    print(zero_bathrooms[
        ["price", "bedrooms", "bathrooms", "sqft_living", "city"]
    ].to_string(index=False))

    print("\n========== OVERLAPPING RECORDS ==========")

    overlap = df[
        (df["bedrooms"] == 0) |
        (df["bathrooms"] == 0)
    ]

    print(f"Total records with zero bedrooms or bathrooms: {len(overlap)}")
    print(f"Also having invalid price: {(overlap['price'] <= 0).sum()}")

    print("\nAnomaly inspection completed.")


if __name__ == "__main__":
    inspect_anomalies()