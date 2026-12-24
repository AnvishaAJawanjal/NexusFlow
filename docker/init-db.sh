#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 \
    -U "$POSTGRES_USER" \
    -d postgres \
    -v app_password="$NEXUSFLOW_DB_PASSWORD" <<'SQL'
CREATE ROLE nexusflow_app LOGIN PASSWORD :'app_password';
CREATE DATABASE nexusflow OWNER nexusflow_app;
SQL
