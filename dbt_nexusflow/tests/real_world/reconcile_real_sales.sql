select *
from {{ ref('real_sales_summary') }}
where total_records != (
    select count(*)
    from {{ source('retail_real', 'transaction_lines') }}
)
or gross_sales_gbp != (
    select coalesce(sum(gross_sales_gbp), 0)
    from {{ ref('real_daily_sales') }}
)
or gross_sales_gbp != (
    select coalesce(sum(gross_sales_gbp), 0)
    from {{ ref('real_product_performance') }}
)
or gross_sales_gbp != (
    select coalesce(sum(gross_sales_gbp), 0)
    from {{ ref('real_country_performance') }}
)
