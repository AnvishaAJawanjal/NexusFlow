SELECT
    f.order_id,
    f.customer_id,
    p.product_name,
    f.order_date,
    f.quantity,
    f.unit_price,
    f.revenue
FROM {{ source('warehouse', 'fact_sales') }} f
LEFT JOIN {{ source('warehouse', 'dim_product') }} p
    ON f.product_id = p.product_id
