import os
import csv
import psycopg
from collections import Counter, defaultdict
from decimal import Decimal

counts = Counter()
totals = defaultdict(Decimal)

with open("data/real_world/classified_full.csv",
          encoding="utf-8") as f:
    for row in csv.DictReader(f):
        category = row["record_type"]
        counts[category] += 1
        totals[category] += Decimal("0")

        if row["quantity"] and row["unit_price"]:
            q = Decimal(row["quantity"])
            p = Decimal(row["unit_price"])

            if q.is_finite() and p.is_finite():
                totals[category] += q * p

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="nexusflow",
    user="nexusflow_app",
    password=os.environ["NEXUSFLOW_DB_PASSWORD"]
) as conn:
    with conn.cursor() as cur:

        cur.execute("""
            SELECT record_type, COUNT(*),
                   COALESCE(SUM(line_value_gbp), 0)
            FROM retail_real.transaction_lines
            GROUP BY record_type
        """)

        results = cur.fetchall()

        cur.execute("""
            SELECT COUNT(*), COUNT(DISTINCT line_id),
                   MIN(line_id), MAX(line_id)
            FROM retail_real.transaction_lines
        """)

        total, unique, first, last = cur.fetchone()

if total != sum(counts.values()) or total != 541909:
    raise ValueError("Warehouse row count mismatch")
if unique != total or first != 1 or last != total:
    raise ValueError("Warehouse line IDs must be unique and contiguous")
if {r[0] for r in results} != set(counts):
    raise ValueError("Warehouse categories differ from the source")

for category, records, amount in results:
    if counts[category] != records:
        raise ValueError(f"Record count mismatch for {category}")
    if totals[category] != amount:
        raise ValueError(f"Monetary value mismatch for {category}")

print("\n===== FULL WAREHOUSE VERIFICATION =====\n")
print("Total records:", total)
print("Unique line IDs:", unique)
print("Record reconciliation: PASSED")
print("Classification reconciliation: PASSED")
print("Monetary value reconciliation: PASSED")
print("\nALL WAREHOUSE CHECKS PASSED")
