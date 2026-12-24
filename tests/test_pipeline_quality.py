import pandas as pd
import subprocess
import sys
import shutil
from pathlib import Path

def test_pipeline_quality(tmp_path):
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
        [sys.executable, str(source / "pipeline.py")],
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, result.stderr

    cleaned = pd.read_csv(tmp_path / "data/staging/cleaned_orders.csv")
    rejected = pd.read_csv(tmp_path / "data/rejected/rejected_orders.csv")

    assert len(cleaned) == 1
    assert len(rejected) == 5
    assert cleaned["revenue"].sum() == 55000
