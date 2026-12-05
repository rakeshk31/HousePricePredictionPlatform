from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]

data_path = PROJECT_ROOT / "data/processed/house_data_cleaned.csv"
metadata_path = PROJECT_ROOT / "artifacts/preprocessing_metadata.json"

df = pd.read_csv(data_path)

with open(metadata_path, encoding="utf-8") as file:
    metadata = json.load(file)

print("========== OUTPUT VALIDATION ==========")

print("Shape:", df.shape)
print("Missing values:", df.isnull().sum().sum())
print("Duplicate rows:", df.duplicated().sum())
print("Invalid prices:", (df["price"] <= 0).sum())

print("\nDerived feature checks:")
print("is_renovated values:", df["is_renovated"].value_counts().to_dict())
print("Property age minimum:", df["property_age"].min())
print("Basement ratio minimum:", df["basement_ratio"].min())

print("\nMetadata final rows:", metadata["final_rows"])

assert len(df) == 4549
assert (df["price"] > 0).all()
assert df.duplicated().sum() == 0
assert df["is_renovated"].isin([0, 1]).all()
assert metadata["final_rows"] == len(df)

print("\nAll preprocessing validation checks passed.")