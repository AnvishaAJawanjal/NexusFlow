# NexusFlow

An end-to-end data engineering and retail intelligence
platform built using Python, PostgreSQL, Apache Airflow,
dbt and Streamlit.

## Overview

NexusFlow automates data ingestion, validation,
transformation, warehouse loading, analytical modelling
and business intelligence reporting.

## Architecture

```mermaid
flowchart TD
    A[CSV Files] --> D[Ingestion]
    B[REST API] --> D
    C[SQLite Database] --> D
    R[UCI Retail Dataset] --> E[Data Quality Layer]
    D --> E
    E --> F[Transformation]
    F --> G[PostgreSQL Warehouse]
    G --> H[dbt Analytics]
    H --> I[Streamlit Dashboard]
    J[Apache Airflow] -. Orchestration .-> D
    J -. Orchestration .-> E
    J -. Orchestration .-> H
```

## Key Features

- Multi-source data ingestion
- Incremental extraction using a watermark
- Data validation and quarantine
- Transaction classification
- PostgreSQL bulk loading using COPY
- Idempotent loading and upserts
- Airflow workflow orchestration
- dbt analytical models and automated tests
- Warehouse reconciliation
- Interactive analytics dashboards
- Docker configuration

## Real-World Dataset Results

| Metric | Result |
|---|---:|
| Transaction records | 541,909 |
| Sales invoices | 19,960 |
| Known customers with sales | 4,338 |
| Classified gross sales | GBP 10,666,684.54 |
| Classified cancellations | GBP 896,812.49 |

These results are based on our classification rules.
Possible duplicate records are flagged but retained.
The figures are not audited financial statements.

## Technology Stack

- Python and Pandas
- PostgreSQL and SQLite
- Apache Airflow
- dbt Core
- SQL
- Streamlit
- Pytest
- Docker configuration

## Airflow Workflows

- nexusflow_etl: multi-source synthetic ETL workflow
- nexusflow_real_world: manually triggered historical
  retail data processing, loading, verification and dbt

## Testing

- Data ingestion and validation tests
- Incremental extraction tests
- Idempotency checks
- dbt model and data quality tests
- Full warehouse reconciliation
- Testing with 541,909 real-world records

## Dataset Attribution

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.

https://doi.org/10.24432/C5BW33

License: Creative Commons Attribution 4.0 International.

The original dataset has been normalized, classified
and transformed for analytical purposes.

## Limitations

- The external retail dataset is historical, not live.
- The API ingestion example uses a local mock API.
- Incremental extraction assumes an append-only source.
- Docker runtime verified for the synthetic ETL workflow.
- Real-world and synthetic monetary values are kept separate.

## Security

Database passwords are supplied through environment
variables. Local credentials, generated datasets,
virtual environments and logs are excluded from Git.

## Author

Developed as a data engineering portfolio project.


## Docker Runtime Verification

Successfully tested on Windows using Docker Desktop and WSL2.

- PostgreSQL 17 container: Healthy
- ETL pipeline and dbt: Successful
- Streamlit dashboard: Working
- Revenue: INR 339,500
- Orders: 18
- Customers: 13

Create a local `.env` with distinct secure values for
`NEXUSFLOW_DB_PASSWORD` and `POSTGRES_ADMIN_PASSWORD`.

```bash
docker compose -p nexusflow-test up --build -d
```

Dashboard: http://localhost:8502

The Docker deployment supports the synthetic workflow.
Real-world retail processing and Airflow run separately.
