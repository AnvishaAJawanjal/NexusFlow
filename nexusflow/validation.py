import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "data/staging/ingested_orders.csv")

quantity = pd.to_numeric(df["quantity"], errors="coerce")
price = pd.to_numeric(df["price"], errors="coerce")
dates = pd.to_datetime(df["order_date"], errors="coerce")

invalid = (
    df.isna().any(axis=1)
    | df["order_id"].duplicated(keep=False)
    | quantity.isna()
    | (quantity <= 0)
    | price.isna()
    | (price < 0)
    | dates.isna()
)

valid = df[~invalid]
rejected = df[invalid]

valid.to_csv(BASE_DIR / "data/staging/validated_orders.csv", index=False)
rejected.to_csv(BASE_DIR / "data/rejected/rejected_orders.csv", index=False)

print("Data validation completed!")
print("Total records:", len(df))
print("Valid records:", len(valid))
print("Rejected records:", len(rejected))

