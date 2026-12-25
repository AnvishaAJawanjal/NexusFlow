from airflow.sdk import dag, task
from datetime import datetime, timezone, timedelta
from pathlib import Path
import subprocess
import os

PROJECT_DIR = Path(__file__).resolve().parent.parent
PYTHON_EXE = PROJECT_DIR / ".venv/Scripts/python.exe"

@dag(
    dag_id="nexusflow_etl",
    start_date=datetime(2026, 12, 24, tzinfo=timezone.utc),
    schedule="30 3 * * *",
    catchup=False,
    max_active_runs=1,
    max_active_tasks=2,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=1)
    },
    tags=["nexusflow", "etl"]
)
def nexusflow_etl():

    @task
    def run_stage(script):
        if script == "load.py":
            if not os.getenv("NEXUSFLOW_DB_PASSWORD"):
                raise RuntimeError("Database credentials unavailable")

        result = subprocess.run(
            [str(PYTHON_EXE), f"nexusflow/{script}"],
            cwd=PROJECT_DIR,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=300
        )

        print(result.stdout)
        result.check_returncode()

    api = run_stage.override(task_id="extract_api")("api_ingestion.py")

    database = run_stage.override(task_id="extract_database")("database_ingestion.py")

    ingest = run_stage.override(task_id="ingestion")("ingestion.py")

    validate = run_stage.override(task_id="validation")("validation.py")

    transform = run_stage.override(task_id="transformation")("transformation.py")

    load = run_stage.override(task_id="load_warehouse")("load.py")


    @task
    def build_dbt():
        password = os.getenv("NEXUSFLOW_DB_PASSWORD")

        if not password:
            raise RuntimeError("Database credentials unavailable")

        env = os.environ.copy()
        env["DBT_ENV_SECRET_NEXUSFLOW_PASSWORD"] = password

        env["WSLENV"] = ":".join(filter(None, [
            env.get("WSLENV"),
            "DBT_ENV_SECRET_NEXUSFLOW_PASSWORD/w"
        ]))

        result = subprocess.run(
            [
                str(PROJECT_DIR / ".venv-dbt/Scripts/dbt.exe"),
                "build",
                "--project-dir", "dbt_nexusflow",
                "--profiles-dir", "dbt_nexusflow",
                "--exclude", "source:retail_real",
                "path:models/real_world", "path:tests/real_world"
            ],
            cwd=PROJECT_DIR,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=600
        )

        print(result.stdout)
        result.check_returncode()

    dbt = build_dbt()

    [api, database] >> ingest >> validate >> transform >> load >> dbt


nexusflow_etl()
