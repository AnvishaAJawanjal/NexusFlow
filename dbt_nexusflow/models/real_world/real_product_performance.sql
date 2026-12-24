{{ config(materialized='table') }}

select
    stock_code,
    min(product) as product_name,
    sum(quantity) as units_sold,
    sum(gross_sales_gbp) as gross_sales_gbp
from {{ ref('stg_real_transactions') }}
where record_type = 'SALE'
group by stock_code
