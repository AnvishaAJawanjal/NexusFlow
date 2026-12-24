import sys
import json
import shutil
import sqlite3
import subprocess
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def prepare(tmp_path, scripts):
    (tmp_path / "nexusflow").mkdir()

    for name in scripts:
        shutil.copy2(
            ROOT / "nexusflow" / name,
            tmp_path / "nexusflow" / name
        )

    for folder in ["raw", "staging", "api", "source"]:
        (tmp_path / "data" / folder).mkdir(parents=True)

def execute(tmp_path, script):
    return subprocess.run(
        [sys.executable, str(tmp_path / "nexusflow" / script)],
        capture_output=True,
        text=True,
        timeout=60
    )

def test_multiple_csv_ingestion(tmp_path):
    prepare(tmp_path, ["ingestion.py"])

    for i in range(2):
        (tmp_path / f"data/raw/orders_{i}.csv").write_text(
            f"order_id,product\n{i+1},Laptop\n"
        )

    result = execute(tmp_path, "ingestion.py")
    assert result.returncode == 0, result.stderr

    data = pd.read_csv(
        tmp_path / "data/staging/ingested_orders.csv"
    )

    assert len(data) == 2
    assert data["source_file"].nunique() == 2

def test_api_ingestion(tmp_path):
    prepare(tmp_path, ["api_ingestion.py"])

    orders = [{
        "order_id": 1,
        "customer_id": 10,
        "product": "Laptop",
        "quantity": 1,
        "price": 50000,
        "order_date": "2026-12-01"
    }]

    (tmp_path / "data/api/orders.json").write_text(
        json.dumps(orders)
    )

    result = execute(tmp_path, "api_ingestion.py")
    assert result.returncode == 0, result.stderr

    data = pd.read_csv(tmp_path / "data/raw/orders_api.csv")
    assert len(data) == 1
    assert data.iloc[0]["order_id"] == 1

def test_database_watermark(tmp_path):
    prepare(tmp_path, ["database_ingestion.py"])

    with sqlite3.connect(
        tmp_path / "data/source/commerce.db"
    ) as conn:
        conn.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY)")
        conn.execute("INSERT INTO orders VALUES (1)")

    first = execute(tmp_path, "database_ingestion.py")
    assert first.returncode == 0

    second = execute(tmp_path, "database_ingestion.py")
    assert "New records extracted: 0" in second.stdout

    with sqlite3.connect(
        tmp_path / "data/source/commerce.db"
    ) as conn:
        conn.execute("INSERT INTO orders VALUES (2)")

    third = execute(tmp_path, "database_ingestion.py")
    assert third.returncode == 0
    assert "New records extracted: 1" in third.stdout

    data = pd.read_csv(tmp_path / "data/raw/orders_database.csv")
    assert len(data) == 2

def test_pipeline_success_logging(tmp_path):
    prepare(tmp_path, ["pipeline.py"])

    for name in ["ingestion.py", "validation.py", "transformation.py"]:
        (tmp_path / "nexusflow" / name).write_text("print('OK')")

    result = execute(tmp_path, "pipeline.py")
    assert result.returncode == 0

    runs = pd.read_csv(tmp_path / "logs/pipeline_runs.csv")
    assert runs.iloc[-1]["status"] == "SUCCESS"
    assert runs.iloc[-1]["stages_completed"] == 3

def test_pipeline_failure_logging(tmp_path):
    prepare(tmp_path, ["pipeline.py"])

    (tmp_path / "nexusflow/ingestion.py").write_text(
        "raise SystemExit(7)"
    )

    result = execute(tmp_path, "pipeline.py")
    assert result.returncode == 7

    runs = pd.read_csv(tmp_path / "logs/pipeline_runs.csv")
    assert runs.iloc[-1]["status"] == "FAILED"
    assert runs.iloc[-1]["stages_completed"] == 0
