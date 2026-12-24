SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS units_sold,
    SUM(revenue) AS total_revenue,
    ROUND(AVG(revenue), 2) AS average_order_value
FROM {{ ref('stg_sales') }}
