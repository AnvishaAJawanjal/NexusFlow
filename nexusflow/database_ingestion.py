import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
target = BASE_DIR / "data/raw/orders_database.csv"

if target.exists():
    existing = pd.read_csv(target)
    watermark = int(existing["order_id"].max()) if not existing.empty else 0
else:
    existing = pd.DataFrame()
    watermark = 0

with sqlite3.connect(
    BASE_DIR / "data/source/commerce.db"
) as conn:

    new_records = pd.read_sql_query("""
        SELECT * FROM orders
        WHERE order_id > ?
        ORDER BY order_id
    """, conn, params=(watermark,))

if not new_records.empty or not target.exists():
    combined = pd.concat(
        [existing, new_records],
        ignore_index=True
    )

    temporary = target.with_suffix(".tmp")
    combined.to_csv(temporary, index=False)
    temporary.replace(target)

print("Previous watermark:", watermark)
print("New records extracted:", len(new_records))

if not new_records.empty:
    print("Updated watermark:", new_records["order_id"].max())
