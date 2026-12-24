{{ config(materialized='table') }}

select
    record_type,
    count(*) as records,
    count(*) filter (
        where missing_customer
    ) as missing_customers,
    count(*) filter (
        where missing_description
    ) as missing_descriptions,
    count(*) filter (
        where possible_duplicate
    ) as possible_duplicates
from {{ ref('stg_real_transactions') }}
group by record_type
