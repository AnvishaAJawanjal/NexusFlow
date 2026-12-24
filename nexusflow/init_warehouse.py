import os
import psycopg
from pathlib import Path
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent.parent
sql = (BASE_DIR / "sql/warehouse_schema.sql").read_text()

with psycopg.connect(
    host=os.getenv("NEXUSFLOW_DB_HOST", "localhost"),
    port=int(os.getenv("NEXUSFLOW_DB_PORT", "5432")),
    dbname="nexusflow",
    user="nexusflow_app",
    password=os.getenv("NEXUSFLOW_DB_PASSWORD") or getpass("NexusFlow password: ")
) as conn:
    conn.execute(sql)

print("Data warehouse schema created successfully!")

