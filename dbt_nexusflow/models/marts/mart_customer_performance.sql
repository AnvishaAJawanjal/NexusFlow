SELECT
    customer_id,
    COUNT(*) AS total_orders,
    SUM(revenue) AS total_spending
FROM {{ ref('stg_sales') }}
GROUP BY customer_id
