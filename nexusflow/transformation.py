import pandas as pd
from decimal import Decimal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "data/staging/validated_orders.csv", converters={"price": Decimal})

# Remove duplicate records
df = df.drop_duplicates()

# Remove missing values
df = df.dropna()

# Convert order date into datetime
df["order_date"] = pd.to_datetime(df["order_date"])

# Calculate revenue
df["revenue"] = df["quantity"] * df["price"]

# Save transformed data
df.to_csv(BASE_DIR / "data/staging/cleaned_orders.csv", index=False)

print("Data transformation successful!")
print(df)
print("Total revenue:", df["revenue"].sum())
