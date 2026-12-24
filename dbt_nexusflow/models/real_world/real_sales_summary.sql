{{ config(materialized='table') }}

select
    count(*) as total_records,
    count(*) filter (
        where record_type = 'SALE'
    ) as sales_lines,
    count(distinct invoice_no) filter (
        where record_type = 'SALE'
    ) as sales_invoices,
    count(distinct customer_id) filter (
        where record_type = 'SALE'
    ) as known_customers,
    sum(gross_sales_gbp) as gross_sales_gbp,
    sum(cancellation_gbp) as cancellation_gbp,
    sum(adjustment_gbp) as adjustment_gbp
from {{ ref('stg_real_transactions') }}
