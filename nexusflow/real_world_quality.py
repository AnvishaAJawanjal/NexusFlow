import sys
import pandas as pd
from pathlib import Path
from zipfile import ZipFile

DATA = Path("data/real_world")

with ZipFile(DATA / "online_retail.zip") as archive:
    filename = next(n for n in archive.namelist()
                    if n.lower().endswith(".xlsx"))
    raw = pd.read_excel(
        archive.read(filename) if False else archive.open(filename),
        nrows=None if "--full" in sys.argv else 25000
    )

df = raw.rename(columns={
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "product",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country"
}).copy()

df.insert(0, "line_id", range(1, len(df) + 1))

df["currency"] = "GBP"

df["invoice_no"] = df["invoice_no"].astype("string").str.strip()
df["stock_code"] = df["stock_code"].astype("string").str.strip()

df["quantity"] = pd.to_numeric(
    df["quantity"], errors="coerce"
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], errors="coerce"
)

df["missing_customer"] = df["customer_id"].isna()
df["missing_description"] = df["product"].isna()
df["possible_duplicate"] = raw.duplicated(keep=False)

cancelled = df["invoice_no"].str.upper().str.startswith(
    "C", na=False
)

invalid = (
    df["invoice_no"].fillna("").eq("") |
    df["stock_code"].fillna("").eq("") |
    df["invoice_date"].isna() |
    df["quantity"].isna() |
    df["unit_price"].isna() |
    df["quantity"].mod(1).ne(0) |
    df["quantity"].isin([float("inf"), float("-inf")]) |
    df["unit_price"].isin([float("inf"), float("-inf")])
)

df["record_type"] = "REVIEW"

df.loc[
    (~cancelled) &
    (df["quantity"] > 0) &
    (df["unit_price"] > 0),
    "record_type"
] = "SALE"

df.loc[
    cancelled &
    (df["quantity"] < 0) &
    (df["unit_price"] >= 0),
    "record_type"
] = "CANCELLATION"

df.loc[
    (~cancelled) &
    (df["quantity"] < 0) &
    (df["unit_price"] >= 0),
    "record_type"
] = "RETURN_OR_ADJUSTMENT"

df.loc[
    (~cancelled) &
    (df["quantity"] > 0) &
    (df["unit_price"] == 0),
    "record_type"
] = "ZERO_PRICE"

df.loc[invalid, "record_type"] = "QUARANTINE"

df["line_value_gbp"] = (
    df["quantity"] * df["unit_price"]
).round(6)

if len(df) != len(raw):
    raise ValueError("Classification changed the row count")
if not df["line_id"].is_unique:
    raise ValueError("Duplicate transaction line IDs")
if df["record_type"].isna().any():
    raise ValueError("Missing transaction classification")

df.to_csv(DATA / ("classified_full.csv" if "--full" in sys.argv else "classified_sample.csv"), index=False)

print("\n===== TRANSACTION CLASSIFICATION =====\n")
print(df["record_type"].value_counts().to_string())

print("\n===== DATA QUALITY FLAGS =====\n")
print("Missing customers:", df["missing_customer"].sum())
print("Missing descriptions:", df["missing_description"].sum())
print("Possible duplicate rows:", df["possible_duplicate"].sum())

print("\nTotal input records:", len(raw))
print("Total classified records:", len(df))

print("\nRecord reconciliation: PASSED")
print("Unique line IDs: PASSED")
print("Classification: COMPLETED")
