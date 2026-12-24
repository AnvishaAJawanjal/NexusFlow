import os
import subprocess
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import urlretrieve
from zipfile import is_zipfile

from airflow.sdk import dag, task

ROOT = Path(__file__).resolve().parent.parent

def run_windows(executable, *args):
    env = os.environ.copy()

    if env.get("NEXUSFLOW_DB_PASSWORD"):
        env["DBT_ENV_SECRET_NEXUSFLOW_PASSWORD"] = (
            env["NEXUSFLOW_DB_PASSWORD"]
        )

    variables = env.get("WSLENV", "").split(":")

    for name in [
        "NEXUSFLOW_DB_PASSWORD",
        "DBT_ENV_SECRET_NEXUSFLOW_PASSWORD"
    ]:
        entry = name + "/w"
        if entry not in variables:
            variables.append(entry)

    env["WSLENV"] = ":".join(
        v for v in variables if v
    )

    subprocess.run(
        [str(ROOT / executable), *args],
        cwd=ROOT,
        env=env,
        check=True
    )

@dag(
    dag_id="nexusflow_real_world",
    schedule=None,
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 0},
    tags=["nexusflow", "real-world", "retail"]
)
def real_world_pipeline():

    @task
    def extract_dataset():
        path = ROOT / "data/real_world/online_retail.zip"
        path.parent.mkdir(parents=True, exist_ok=True)

        if not path.exists():
            temp = path.with_suffix(".part")

            urlretrieve(
                "https://archive.ics.uci.edu/static/public/352/online+retail.zip",
                temp
            )

            if not is_zipfile(temp):
                raise ValueError("Invalid dataset archive")

            temp.replace(path)

        if not is_zipfile(path):
            raise ValueError("Invalid dataset archive")

        print("Dataset ready")

    @task
    def classify_transactions():
        run_windows(
            ".venv/Scripts/python.exe",
            "nexusflow/real_world_quality.py",
            "--full"
        )

    @task
    def load_warehouse():
        run_windows(
            ".venv/Scripts/python.exe",
            "nexusflow/load_real_world.py",
            "--full"
        )

    @task
    def verify_warehouse():
        run_windows(
            ".venv/Scripts/python.exe",
            "nexusflow/verify_real_world.py"
        )

    @task
    def build_dbt():
        run_windows(
            ".venv-dbt/Scripts/dbt.exe",
            "build",
            "--project-dir", "dbt_nexusflow",
            "--profiles-dir", "dbt_nexusflow",
            "--select",
            "path:models/real_world",
            "path:tests/real_world"
        )

    extract_dataset() >> classify_transactions() >> \
        load_warehouse() >> verify_warehouse() >> build_dbt()

real_world_pipeline()
