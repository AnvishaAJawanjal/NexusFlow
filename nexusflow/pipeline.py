import subprocess
import sys
import argparse
import time
import logging
import csv
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "pipeline.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

parser = argparse.ArgumentParser()
parser.add_argument("--load", action="store_true")
parser.add_argument("--all-sources", action="store_true")
args = parser.parse_args()

stages = []

if args.all_sources:
    stages.extend([
        "api_ingestion.py",
        "database_ingestion.py"
    ])

stages.extend([
    "ingestion.py",
    "validation.py",
    "transformation.py"
])

if args.load:
    stages.append("load.py")

run_id = uuid.uuid4().hex[:12]
started_at = datetime.now(timezone.utc).isoformat()
start = time.perf_counter()
status = "FAILED"
completed = 0

logging.info("Pipeline started | Run ID: %s", run_id)

try:
    for stage in stages:
        stage_start = time.perf_counter()
        logging.info("Running: %s", stage)

        subprocess.run(
            [sys.executable, str(BASE_DIR / stage)],
            check=True
        )

        completed += 1

        logging.info(
            "Completed: %s | %.2f seconds",
            stage,
            time.perf_counter() - stage_start
        )

    status = "SUCCESS"
    logging.info("NexusFlow pipeline completed successfully!")

except subprocess.CalledProcessError as error:
    logging.error("Pipeline stage failed: %s", error)
    raise SystemExit(error.returncode or 1)

finally:
    duration = round(time.perf_counter() - start, 2)

    audit_file = LOG_DIR / "pipeline_runs.csv"
    write_header = not audit_file.exists()

    with audit_file.open("a", newline="") as file:
        writer = csv.writer(file)

        if write_header:
            writer.writerow([
                "run_id", "started_at", "status",
                "duration_seconds", "stages_completed"
            ])

        writer.writerow([
            run_id, started_at, status,
            duration, completed
        ])

    logging.info("Run status: %s | %.2f seconds", status, duration)
