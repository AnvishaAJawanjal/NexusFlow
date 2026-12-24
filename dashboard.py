import os
import streamlit as st
import pandas as pd
import psycopg

st.set_page_config(
    page_title="NexusFlow",
    page_icon="📊",
    layout="wide"
)

st.title("NexusFlow | E-commerce Analytics")

password = os.getenv("NEXUSFLOW_DB_PASSWORD") or st.sidebar.text_input(
    "Database password",
    type="password"
)

if not password:
    st.info("Enter your NexusFlow database password.")
    st.stop()

def read_query(conn, query):
    with conn.cursor() as cur:
        cur.execute(query)
        return pd.DataFrame(
            cur.fetchall(),
            columns=[c.name for c in cur.description]
        )

try:
    with psycopg.connect(
        host=os.getenv("NEXUSFLOW_DB_HOST", "localhost"),
        port=int(os.getenv("NEXUSFLOW_DB_PORT", "5432")),
        dbname="nexusflow",
        user="nexusflow_app",
        password=password
    ) as conn:

        summary = read_query(
            conn,
            "SELECT * FROM analytics.mart_sales_summary"
        ).iloc[0]

        products = read_query(conn, """
            SELECT * FROM analytics.mart_product_performance
            ORDER BY total_revenue DESC
        """)

        daily = read_query(conn, """
            SELECT * FROM analytics.mart_daily_sales
            ORDER BY order_date
        """)

        customers = read_query(conn, """
            SELECT * FROM analytics.mart_customer_performance
            ORDER BY total_spending DESC
        """)

except psycopg.Error:
    st.error("Database connection or query failed.")
    st.stop()

a, b, c, d = st.columns(4)

a.metric("Revenue", f"₹{summary.total_revenue:,.0f}")
b.metric("Orders", summary.total_orders)
c.metric("Customers", summary.total_customers)
d.metric("Average order", f"₹{summary.average_order_value:,.0f}")

products["total_revenue"] = pd.to_numeric(
    products["total_revenue"]
)

daily["total_revenue"] = pd.to_numeric(
    daily["total_revenue"]
)

daily["order_date"] = pd.to_datetime(daily["order_date"])

left, right = st.columns(2)

with left:
    st.subheader("Revenue by product")
    st.bar_chart(
        products.set_index("product_name")["total_revenue"]
    )

with right:
    st.subheader("Daily revenue")
    st.line_chart(
        daily.set_index("order_date")["total_revenue"]
    )

st.subheader("Customer performance")
st.dataframe(customers, use_container_width=True)

st.sidebar.success("PostgreSQL connected")
st.sidebar.caption("Data source: dbt marts")

# PIPELINE_MONITORING

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

st.divider()
st.header("Pipeline Health")

audit_file = BASE_DIR / "logs/pipeline_runs.csv"

if audit_file.exists():
    runs = pd.read_csv(audit_file)

    if not runs.empty:
        latest = runs.iloc[-1]

        success_rate = (
            runs["status"].eq("SUCCESS").mean() * 100
        )

        a, b, c, d = st.columns(4)

        a.metric("Total runs", len(runs))
        b.metric("Latest status", latest["status"])
        c.metric("Success rate", f"{success_rate:.1f}%")
        d.metric(
            "Last duration",
            f"{latest['duration_seconds']:.2f}s"
        )

        st.subheader("Execution history")
        st.dataframe(
            runs.tail(10).iloc[::-1],
            use_container_width=True
        )

        st.subheader("Execution time trend")
        st.line_chart(runs["duration_seconds"])
else:
    st.info("No pipeline executions recorded yet.")

st.divider()
st.header("Data Quality")

valid_file = BASE_DIR / "data/staging/validated_orders.csv"
rejected_file = BASE_DIR / "data/rejected/rejected_orders.csv"

if valid_file.exists() and rejected_file.exists():
    valid = len(pd.read_csv(valid_file))
    rejected = len(pd.read_csv(rejected_file))
    total = valid + rejected

    a, b, c = st.columns(3)

    a.metric("Valid records", valid)
    b.metric("Rejected records", rejected)
    c.metric(
        "Validation pass rate",
        f"{valid / total * 100:.1f}%" if total else "N/A"
    )
