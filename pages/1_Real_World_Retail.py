import os
import pandas as pd
import psycopg
import streamlit as st

st.set_page_config(
    page_title="NexusFlow | Retail Analytics",
    layout="wide"
)

st.title("NexusFlow — Retail Intelligence")
st.caption("UCI Online Retail Dataset | 2010–2011 | GBP")

password = os.getenv("NEXUSFLOW_DB_PASSWORD")

if not password:
    password = st.sidebar.text_input(
        "Database password",
        type="password"
    )

if not password:
    st.info("Enter your NexusFlow database password.")
    st.stop()

def query(sql):
    with psycopg.connect(
        host=os.getenv("NEXUSFLOW_DB_HOST", "localhost"),
        port=int(os.getenv("NEXUSFLOW_DB_PORT", "5432")),
        dbname="nexusflow",
        user="nexusflow_app",
        password=password
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            return pd.DataFrame(
                cur.fetchall(),
                columns=[c.name for c in cur.description]
            )

try:
    summary = query(
        "SELECT * FROM analytics.real_sales_summary"
    ).iloc[0]

    daily = query("""
        SELECT *
        FROM analytics.real_daily_sales
        ORDER BY sales_date
    """)

    products = query("""
        SELECT *
        FROM analytics.real_product_performance
        ORDER BY gross_sales_gbp DESC
        LIMIT 10
    """)

    countries = query("""
        SELECT *
        FROM analytics.real_country_performance
        ORDER BY gross_sales_gbp DESC
        LIMIT 10
    """)

    quality = query("""
        SELECT *
        FROM analytics.real_quality_summary
        ORDER BY records DESC
    """)

except psycopg.Error as exc:
    st.error(f"Database query failed: {type(exc).__name__}")
    st.stop()

a, b, c = st.columns(3)

a.metric("Transaction records",
         f"{summary['total_records']:,}")

b.metric("Sales invoices",
         f"{summary['sales_invoices']:,}")

c.metric("Known customers",
         f"{summary['known_customers']:,}")

a, b, c = st.columns(3)

a.metric("Gross sales",
         f"£{summary['gross_sales_gbp']:,.2f}")

b.metric("Cancellations",
         f"£{summary['cancellation_gbp']:,.2f}")

c.metric("Returns / adjustments",
         f"£{summary['adjustment_gbp']:,.2f}")

st.divider()

st.subheader("Daily sales trend (GBP)")

daily["sales_date"] = pd.to_datetime(
    daily["sales_date"]
)

daily["gross_sales_gbp"] = (
    daily["gross_sales_gbp"].astype(float)
)

st.line_chart(
    daily.set_index("sales_date")["gross_sales_gbp"]
)

left, right = st.columns(2)

with left:
    st.subheader("Top 10 products")

    products["gross_sales_gbp"] = (
        products["gross_sales_gbp"].astype(float)
    )

    st.bar_chart(
        products.set_index("stock_code")["gross_sales_gbp"]
    )

    st.dataframe(products, hide_index=True)

with right:
    st.subheader("Top 10 countries")

    countries["gross_sales_gbp"] = (
        countries["gross_sales_gbp"].astype(float)
    )

    st.bar_chart(
        countries.set_index("country")["gross_sales_gbp"]
    )

    st.dataframe(countries, hide_index=True)

st.divider()

st.subheader("Data quality monitoring")

st.bar_chart(
    quality.set_index("record_type")["records"]
)

st.dataframe(quality, hide_index=True)

st.caption(
    "Classification-based analytics. "
    "Possible duplicates are flagged but retained. "
    "Figures are not audited financial statements."
)

st.markdown(
    "Dataset: [UCI Online Retail — Chen, D. (2015)]"
    "(https://doi.org/10.24432/C5BW33) | CC BY 4.0"
)
