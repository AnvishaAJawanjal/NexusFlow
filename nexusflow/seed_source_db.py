import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

with sqlite3.connect(
    BASE_DIR / "data/source/commerce.db"
) as conn:

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product TEXT,
            quantity INTEGER,
            price REAL,
            order_date TEXT
        )
    """)

    conn.executemany("""
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?, ?, ?)
    """, [
        (1014, 510, "Tablet", 1, 18000, "2026-12-14"),
        (1015, 505, "Keyboard", 1, 1500, "2026-12-15"),
        (1016, 511, "Smartphone", 2, 25000, "2026-12-16"),
        (1018, 513, "Laptop", 1, 55000, "2026-12-18")
    ])

print("Source database ready!")
