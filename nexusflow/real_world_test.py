import pandas as pd
import requests
import shutil
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data/real_world"

DATA.mkdir(parents=True, exist_ok=True)

archive_path = DATA / "online_retail.zip"

if not archive_path.exists():
    print("Downloading UCI Online Retail dataset...", flush=True)

    response = requests.get(
        "https://archive.ics.uci.edu/static/public/352/online+retail.zip",
        timeout=180
    )
    response.raise_for_status()
    archive_path.write_bytes(response.content)

with ZipFile(archive_path) as archive:
    filename = next(
        name for name in archive.namelist()
        if name.lower().endswith(".xlsx")
    )

    raw = pd.read_excel(
        BytesIO(archive.read(filename)),
        nrows=25000
    )

orders = pd.DataFrame({
    "order_id": range(1, len(raw) + 1),
    "customer_id": raw["CustomerID"],
    "product": raw["Description"],
    "quantity": raw["Quantity"],
    "price": raw["UnitPrice"],
    "order_date": pd.to_datetime(raw["InvoiceDate"]).dt.date,
    "invoice_no": raw["InvoiceNo"].astype("string"),
    "stock_code": raw["StockCode"].astype("string"),
    "country": raw["Country"],
    "currency": "GBP"
})

start = time.perf_counter()

with TemporaryDirectory() as folder:
    test_root = Path(folder)

    (test_root / "nexusflow").mkdir()

    for name in [
        "ingestion.py",
        "validation.py",
        "transformation.py",
        "pipeline.py"
    ]:
        shutil.copy2(
            BASE / "nexusflow" / name,
            test_root / "nexusflow" / name
        )

    for name in ["raw", "staging", "rejected"]:
        (test_root / "data" / name).mkdir(parents=True)

    orders.to_csv(
        test_root / "data/raw/orders_uci.csv",
        index=False
    )

    subprocess.run(
        [sys.executable, str(test_root / "nexusflow/pipeline.py")],
        check=True
    )

    valid = pd.read_csv(
        test_root / "data/staging/cleaned_orders.csv"
    )

    rejected = pd.read_csv(
        test_root / "data/rejected/rejected_orders.csv"
    )

    assert len(valid) + len(rejected) == len(raw)
    assert valid["order_id"].is_unique

    valid.to_csv(DATA / "validated_sample.csv", index=False)
    rejected.to_csv(DATA / "rejected_sample.csv", index=False)

    print("\nREAL WORLD TEST RESULTS")
    print("Input records:", len(raw))
    print("Valid records:", len(valid))
    print("Rejected records:", len(rejected))
    print("Unique source invoices:", raw["InvoiceNo"].nunique())
    print("Missing customer IDs:", raw["CustomerID"].isna().sum())
    print("Execution time:", round(time.perf_counter() - start, 2))
    print("Record reconciliation test: PASSED")
