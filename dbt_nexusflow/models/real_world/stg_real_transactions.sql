{{ config(materialized='view') }}

select
    *,
    invoice_date::date as sales_date,
    case when record_type = 'SALE'
        then line_value_gbp else 0
    end as gross_sales_gbp,
    case when record_type = 'CANCELLATION'
        then -line_value_gbp else 0
    end as cancellation_gbp,
    case when record_type = 'RETURN_OR_ADJUSTMENT'
        then -line_value_gbp else 0
    end as adjustment_gbp
from {{ source('retail_real', 'transaction_lines') }}
