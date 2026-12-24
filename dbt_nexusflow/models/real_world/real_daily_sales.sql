{{ config(materialized='table') }}

select
    sales_date,
    sum(gross_sales_gbp) as gross_sales_gbp,
    sum(cancellation_gbp) as cancellation_gbp,
    sum(adjustment_gbp) as adjustment_gbp
from {{ ref('stg_real_transactions') }}
where sales_date is not null
group by sales_date
