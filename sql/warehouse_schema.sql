CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_id BIGINT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    order_date DATE PRIMARY KEY,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL
);

CREATE TABLE IF NOT EXISTS warehouse.fact_sales (
    order_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL
        REFERENCES warehouse.dim_customer(customer_id),
    product_id BIGINT NOT NULL
        REFERENCES warehouse.dim_product(product_id),
    order_date DATE NOT NULL
        REFERENCES warehouse.dim_date(order_date),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    revenue NUMERIC GENERATED ALWAYS AS
        (quantity * unit_price) STORED
);
