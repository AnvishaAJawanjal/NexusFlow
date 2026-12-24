{{ config(materialized='table') }}

select
    coalesce(country, 'Unknown') as country,
    count(distinct invoice_no) filter (
        where record_type = 'SALE'
    ) as sales_invoices,
    sum(gross_sales_gbp) as gross_sales_gbp,
    sum(cancellation_gbp) as cancellation_gbp
from {{ ref('stg_real_transactions') }}
group by coalesce(country, 'Unknown')
