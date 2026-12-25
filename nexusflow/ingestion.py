import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

files = sorted((BASE_DIR / "data/raw").glob("orders*.csv"))

if not files:
    raise FileNotFoundError("No order files found.")

datasets = []

for file in files:
    # Preserve exact identifiers and prices until validation.
    df = pd.read_csv(file, dtype=str)
    df["source_file"] = file.name
    datasets.append(df)

    print(f"Ingested {file.name}: {len(df)} records")

combined = pd.concat(datasets, ignore_index=True)

combined.to_csv(
    BASE_DIR / "data/staging/ingested_orders.csv",
    index=False
)

print("Data ingestion successful!")
print("Total files:", len(files))
print("Total records:", len(combined))
