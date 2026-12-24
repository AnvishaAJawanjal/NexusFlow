import requests
import pandas as pd
import argparse
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread

BASE_DIR = Path(__file__).resolve().parent.parent

def fetch_orders(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    df = pd.DataFrame(response.json())

    df.to_csv(
        BASE_DIR / "data/raw/orders_api.csv",
        index=False
    )

    print("API ingestion successful!")
    print("Records extracted:", len(df))

parser = argparse.ArgumentParser()
parser.add_argument("--url")
args = parser.parse_args()

if args.url:
    fetch_orders(args.url)
else:
    handler = partial(
        SimpleHTTPRequestHandler,
        directory=str(BASE_DIR / "data/api")
    )

    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        try:
            port = server.server_address[1]
            fetch_orders(f"http://127.0.0.1:{port}/orders.json")
        finally:
            server.shutdown()
            thread.join()
