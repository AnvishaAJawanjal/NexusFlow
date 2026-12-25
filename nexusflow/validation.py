import pandas as pd
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "data/staging/ingested_orders.csv", dtype=str)


def warehouse_number(value, minimum, maximum, scale=0):
    try:
        number = Decimal(str(value))
        if not number.is_finite() or not minimum <= number <= maximum:
            return None
        rounded = number.quantize(Decimal(1).scaleb(-scale))
        if rounded != number:
            return None
        return str(rounded) if rounded else "0"
    except InvalidOperation:
        return None


normalized = df.copy()
for column in ("order_id", "customer_id"):
    normalized[column] = df[column].map(
        lambda value: warehouse_number(value, -(2**63), 2**63 - 1)
    )
normalized["quantity"] = df["quantity"].map(
    lambda value: warehouse_number(value, 1, 2**31 - 1)
)
normalized["price"] = df["price"].map(
    lambda value: warehouse_number(value, 0, Decimal("9999999999.99"), 2)
)
dates = pd.to_datetime(df["order_date"], errors="coerce")

invalid = (
    normalized.isna().any(axis=1)
    | normalized["order_id"].duplicated(keep=False)
    | dates.isna()
)

valid = normalized[~invalid]
rejected = df[invalid]

valid.to_csv(BASE_DIR / "data/staging/validated_orders.csv", index=False)
rejected.to_csv(BASE_DIR / "data/rejected/rejected_orders.csv", index=False)

print("Data validation completed!")
print("Total records:", len(df))
print("Valid records:", len(valid))
print("Rejected records:", len(rejected))

# Ingestion combines the full snapshot, even when extraction found no new rows.
if valid.empty:
    raise SystemExit("Validation failed: no valid orders in the input snapshot.")

