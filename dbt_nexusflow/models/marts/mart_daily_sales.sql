SELECT
    order_date,
    COUNT(*) AS total_orders,
    SUM(revenue) AS total_revenue
FROM {{ ref('stg_sales') }}
GROUP BY order_date
