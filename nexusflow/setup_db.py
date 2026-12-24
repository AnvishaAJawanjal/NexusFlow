import psycopg
from getpass import getpass

password = getpass("Enter PostgreSQL password: ")

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="postgres",
    user="postgres",
    password=password,
    autocommit=True,
    connect_timeout=5
) as conn:

    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            ("nexusflow",)
        )

        if cur.fetchone() is None:
            cur.execute("CREATE DATABASE nexusflow")
            print("NexusFlow database created successfully!")
        else:
            print("NexusFlow database already exists!")
