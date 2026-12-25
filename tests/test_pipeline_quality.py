import pandas as pd
import subprocess
import sys
import shutil
import pytest
from pathlib import Path

@pytest.fixture
def pipeline(tmp_path):
    root = Path(__file__).resolve().parent.parent

    source = tmp_path / "nexusflow"
    source.mkdir()

    for name in [
        "ingestion.py",
        "validation.py",
        "transformation.py",
        "pipeline.py"
    ]:
        shutil.copy2(root / "nexusflow" / name, source / name)

    for folder in ["raw", "staging", "rejected"]:
        (tmp_path / "data" / folder).mkdir(parents=True)

    return source / "pipeline.py"


def test_pipeline_quality(tmp_path, pipeline):
    dataset = """order_id,customer_id,product,quantity,price,order_date
1001,501,Laptop,1,55000,2026-12-01
1002,502,Mouse,-2,500,2026-12-02
1003,503,Keyboard,1,1500,invalid-date
1004,504,Monitor,1,,2026-12-04
1005,505,Headphones,2,2000,2026-12-05
1005,505,Headphones,2,2000,2026-12-05
"""

    (tmp_path / "data/raw/orders.csv").write_text(dataset)

    result = subprocess.run(
        [sys.executable, str(pipeline)],
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, result.stderr

    cleaned = pd.read_csv(tmp_path / "data/staging/cleaned_orders.csv")
    rejected = pd.read_csv(tmp_path / "data/rejected/rejected_orders.csv")

    assert len(cleaned) == 1
    assert len(rejected) == 5
    assert cleaned["revenue"].sum() == 55000


HEADER = "order_id,customer_id,product,quantity,price,order_date\n"


def test_warehouse_numeric_limits(tmp_path, pipeline):
    rows = [
        "bad,1,A,1,1", "2,bad,A,1,1", "3,1.1,A,1,1", "4,1,A,2.5,1",
        "5,1,A,1,inf", "6,1,A,1,10000000000", "7,1,A,2147483648,1",
        "9223372036854775808,1,A,1,1", "9,1,A,1,1.001",
        "10,1,A,1,1", "010,1,A,1,1",
        "9223372036854775807,501.0,A,2.0,9999999999.99",
    ]
    (tmp_path / "data/raw/orders.csv").write_text(
        HEADER + "".join(row + ",2026-12-01\n" for row in rows)
    )
    subprocess.run([sys.executable, str(pipeline)], check=True)
    cleaned = pd.read_csv(tmp_path / "data/staging/cleaned_orders.csv", dtype=str)
    assert cleaned[["order_id", "customer_id", "quantity", "price"]].values.tolist() == [
        ["9223372036854775807", "501", "2", "9999999999.99"]
    ]
    assert len(pd.read_csv(tmp_path / "data/rejected/rejected_orders.csv")) == len(rows) - 1


@pytest.mark.parametrize("row", ["", "1,2,A,-1,1,2026-12-01\n"])
def test_empty_or_rejected_snapshot_fails(tmp_path, pipeline, row):
    (tmp_path / "data/raw/orders.csv").write_text(HEADER + row)
    result = subprocess.run([sys.executable, str(pipeline)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "no valid orders" in result.stderr
    assert not (tmp_path / "data/staging/cleaned_orders.csv").exists()
    assert len(pd.read_csv(tmp_path / "data/rejected/rejected_orders.csv")) == int(bool(row))
    run = pd.read_csv(tmp_path / "logs/pipeline_runs.csv").iloc[-1]
    assert run["status"] == "FAILED"
    assert run["stages_completed"] == 1
