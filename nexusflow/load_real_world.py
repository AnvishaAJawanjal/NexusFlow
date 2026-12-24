import sys
import os
import csv
import psycopg
from pathlib import Path
from decimal import Decimal

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data/real_world" / ("classified_full.csv" if "--full" in sys.argv else "classified_sample.csv")

def numeric(value):
    if not value:
        return None
    number = Decimal(value)
    return number if number.is_finite() else None

conn = psycopg.connect(
    host="localhost",
    port=5432,
    dbname="nexusflow",
    user="nexusflow_app",
    password=os.environ["NEXUSFLOW_DB_PASSWORD"]
)

with conn:
    with conn.cursor() as cur:

        cur.execute("""
            CREATE SCHEMA IF NOT EXISTS retail_real;

            CREATE TABLE IF NOT EXISTS
            retail_real.transaction_lines (
                line_id BIGINT PRIMARY KEY,
                invoice_no TEXT,
                stock_code TEXT,
                product TEXT,
                quantity NUMERIC,
                unit_price NUMERIC,
                invoice_date TIMESTAMP,
                customer_id TEXT,
                country TEXT,
                currency TEXT NOT NULL
                    CHECK (currency = 'GBP'),
                record_type TEXT NOT NULL,
                missing_customer BOOLEAN,
                missing_description BOOLEAN,
                possible_duplicate BOOLEAN,
                line_value_gbp NUMERIC GENERATED ALWAYS
                    AS (quantity * unit_price) STORED
            );
        """)

        cur.execute("""
            CREATE TEMP TABLE retail_stage
            (LIKE retail_real.transaction_lines)
            ON COMMIT DROP
        """)

        columns = """
            line_id, invoice_no, stock_code, product,
            quantity, unit_price, invoice_date,
            customer_id, country, currency, record_type,
            missing_customer, missing_description,
            possible_duplicate
        """

        count = 0

        with FILE.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)

            with cur.copy(
                f"COPY retail_stage ({columns}) FROM STDIN"
            ) as copy:

                for row in reader:
                    copy.write_row((
                        int(row["line_id"]),
                        row["invoice_no"] or None,
                        row["stock_code"] or None,
                        row["product"] or None,
                        numeric(row["quantity"]),
                        numeric(row["unit_price"]),
                        row["invoice_date"] or None,
                        row["customer_id"] or None,
                        row["country"] or None,
                        row["currency"],
                        row["record_type"],
                        row["missing_customer"].lower() == "true",
                        row["missing_description"].lower() == "true",
                        row["possible_duplicate"].lower() == "true"
                    ))
                    count += 1

        cur.execute(f"""
            INSERT INTO retail_real.transaction_lines AS target
            ({columns})
            SELECT {columns} FROM retail_stage
            ON CONFLICT (line_id) DO UPDATE SET invoice_no = EXCLUDED.invoice_no, stock_code = EXCLUDED.stock_code, product = EXCLUDED.product, quantity = EXCLUDED.quantity, unit_price = EXCLUDED.unit_price, invoice_date = EXCLUDED.invoice_date, customer_id = EXCLUDED.customer_id, country = EXCLUDED.country, currency = EXCLUDED.currency, record_type = EXCLUDED.record_type, missing_customer = EXCLUDED.missing_customer, missing_description = EXCLUDED.missing_description, possible_duplicate = EXCLUDED.possible_duplicate WHERE (target.invoice_no, target.stock_code, target.product, target.quantity, target.unit_price, target.invoice_date, target.customer_id, target.country, target.currency, target.record_type, target.missing_customer, target.missing_description, target.possible_duplicate) IS DISTINCT FROM (EXCLUDED.invoice_no, EXCLUDED.stock_code, EXCLUDED.product, EXCLUDED.quantity, EXCLUDED.unit_price, EXCLUDED.invoice_date, EXCLUDED.customer_id, EXCLUDED.country, EXCLUDED.currency, EXCLUDED.record_type, EXCLUDED.missing_customer, EXCLUDED.missing_description, EXCLUDED.possible_duplicate)
        """)

        inserted = cur.rowcount

        cur.execute("""
            SELECT COUNT(*)
            FROM retail_real.transaction_lines
        """)

        total = cur.fetchone()[0]

        cur.execute("""
            SELECT record_type, COUNT(*)
            FROM retail_real.transaction_lines
            GROUP BY record_type
            ORDER BY record_type
        """)

        print("\n===== REAL WORLD WAREHOUSE =====\n")

        for category, records in cur.fetchall():
            print(category, ":", records)

        print("\nInput records:", count)
        print("Records inserted or updated:", inserted)
        print("Total warehouse records:", total)

print("\nWAREHOUSE LOAD SUCCESSFUL")
