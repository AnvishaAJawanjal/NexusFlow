import os
import psycopg
from pathlib import Path
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent.parent

with psycopg.connect(
    host=os.getenv("NEXUSFLOW_DB_HOST", "localhost"),
    port=int(os.getenv("NEXUSFLOW_DB_PORT", "5432")),
    dbname="nexusflow",
    user="nexusflow_app",
    password=os.getenv("NEXUSFLOW_DB_PASSWORD") or getpass("NexusFlow password: ")
) as conn:

    conn.execute((BASE_DIR / "sql/analytics.sql").read_text())

    with conn.cursor() as cur:

        cur.execute("SELECT * FROM warehouse.sales_summary")
        labels = [column.name for column in cur.description]

        for label, value in zip(labels, cur.fetchone()):
            print(f"{label}: {value}")

        cur.execute("""
            SELECT product_name, total_revenue
            FROM warehouse.product_performance
            ORDER BY total_revenue DESC
            LIMIT 1
        """)

        print("Top product:", cur.fetchone())

print("Analytics views created successfully!")

