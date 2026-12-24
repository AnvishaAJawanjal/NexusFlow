SELECT *
FROM {{ ref('stg_sales') }}
WHERE quantity <= 0
   OR unit_price < 0
   OR revenue <> quantity * unit_price
