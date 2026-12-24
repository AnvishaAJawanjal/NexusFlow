#!/bin/sh
set -e

mkdir -p data/raw data/staging data/rejected data/source logs

python nexusflow/seed_source_db.py
python nexusflow/init_warehouse.py
python nexusflow/pipeline.py --all-sources --load

/opt/dbt/bin/dbt build \
    --project-dir dbt_nexusflow \
    --profiles-dir dbt_nexusflow
