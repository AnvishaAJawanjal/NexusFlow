import os
import psycopg
from pathlib import Path
from getpass import getpass
from csv import DictReader
from datetime import date
from decimal import Decimal

BASE_DIR = Path(__file__).resolve().parent.parent

with open(BASE_DIR / "data/staging/cleaned_orders.csv") as file:
    orders = list(DictReader(file))

changed = 0
unchanged = 0

with psycopg.connect(
    host=os.getenv("NEXUSFLOW_DB_HOST", "localhost"),
    port=int(os.getenv("NEXUSFLOW_DB_PORT", "5432")),
    dbname="nexusflow",
    user="nexusflow_app",
    password=os.getenv("NEXUSFLOW_DB_PASSWORD") or getpass("NexusFlow password: ")
) as conn:

    with conn.cursor() as cur:

        for row in orders:
            customer = int(row["customer_id"])
            product = row["product"]
            order_date = date.fromisoformat(row["order_date"][:10])

            cur.execute("""
                INSERT INTO warehouse.dim_customer
                VALUES (%s) ON CONFLICT DO NOTHING
            """, (customer,))

            cur.execute("""
                INSERT INTO warehouse.dim_product (product_name)
                VALUES (%s) ON CONFLICT DO NOTHING
            """, (product,))

            cur.execute("""
                SELECT product_id
                FROM warehouse.dim_product
                WHERE product_name = %s
            """, (product,))

            product_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO warehouse.dim_date
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (
                order_date, order_date.year,
                order_date.month, order_date.day
            ))

            cur.execute("""
                INSERT INTO warehouse.fact_sales AS target
                (order_id, customer_id, product_id,
                 order_date, quantity, unit_price)
                VALUES (%s, %s, %s, %s, %s, %s)

                ON CONFLICT (order_id) DO UPDATE SET
                    customer_id = EXCLUDED.customer_id,
                    product_id = EXCLUDED.product_id,
                    order_date = EXCLUDED.order_date,
                    quantity = EXCLUDED.quantity,
                    unit_price = EXCLUDED.unit_price

                WHERE (
                    target.customer_id,
                    target.product_id,
                    target.order_date,
                    target.quantity,
                    target.unit_price
                ) IS DISTINCT FROM (
                    EXCLUDED.customer_id,
                    EXCLUDED.product_id,
                    EXCLUDED.order_date,
                    EXCLUDED.quantity,
                    EXCLUDED.unit_price
                )
            """, (
                int(row["order_id"]),
                customer,
                product_id,
                order_date,
                int(row["quantity"]),
                Decimal(row["price"])
            ))

            if cur.rowcount == 0:
                unchanged += 1
            else:
                changed += 1

        cur.execute("""
            SELECT COUNT(*), SUM(revenue)
            FROM warehouse.fact_sales
        """)

        count, revenue = cur.fetchone()

print("Incremental loading completed!")
print("New or updated records:", changed)
print("Unchanged records:", unchanged)
print("Total warehouse orders:", count)
print("Total revenue:", revenue)

