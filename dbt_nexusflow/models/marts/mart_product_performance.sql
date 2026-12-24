SELECT
    product_name,
    SUM(quantity) AS units_sold,
    SUM(revenue) AS total_revenue
FROM {{ ref('stg_sales') }}
GROUP BY product_name
