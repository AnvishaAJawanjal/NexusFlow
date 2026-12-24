CREATE OR REPLACE VIEW warehouse.sales_summary AS
SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS units_sold,
    SUM(revenue) AS total_revenue,
    ROUND(AVG(revenue), 2) AS average_order_value
FROM warehouse.fact_sales;

CREATE OR REPLACE VIEW warehouse.product_performance AS
SELECT
    p.product_name,
    SUM(f.quantity) AS units_sold,
    SUM(f.revenue) AS total_revenue
FROM warehouse.fact_sales f
JOIN warehouse.dim_product p
    ON f.product_id = p.product_id
GROUP BY p.product_name;

CREATE OR REPLACE VIEW warehouse.daily_sales AS
SELECT
    order_date,
    COUNT(*) AS total_orders,
    SUM(revenue) AS total_revenue
FROM warehouse.fact_sales
GROUP BY order_date;

CREATE OR REPLACE VIEW warehouse.customer_performance AS
SELECT
    customer_id,
    COUNT(*) AS total_orders,
    SUM(revenue) AS total_spending
FROM warehouse.fact_sales
GROUP BY customer_id;
