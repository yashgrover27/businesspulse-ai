DROP TABLE IF EXISTS fact_sales, dim_customer, dim_product, dim_store, dim_date;

CREATE TABLE dim_customer (
    customer_key INT PRIMARY KEY,
    gender TEXT NOT NULL, age INT NOT NULL, city TEXT NOT NULL,
    state TEXT NOT NULL, country TEXT NOT NULL,
    country_full TEXT NOT NULL, continent TEXT NOT NULL
);
CREATE TABLE dim_product (
    product_key INT PRIMARY KEY,
    product_name TEXT NOT NULL, brand TEXT NOT NULL,
    category TEXT NOT NULL, subcategory TEXT NOT NULL,
    cost NUMERIC(14,6) NOT NULL, price NUMERIC(14,6) NOT NULL
);
CREATE TABLE dim_store (
    store_key INT PRIMARY KEY,
    country_code TEXT NOT NULL, country_name TEXT NOT NULL, state TEXT NOT NULL,
    open_date DATE NOT NULL, close_date DATE, status TEXT
);
CREATE TABLE dim_date (
    date_day DATE PRIMARY KEY,
    year INT NOT NULL, quarter INT NOT NULL, month INT NOT NULL
);
INSERT INTO dim_date
SELECT d::date, EXTRACT(YEAR FROM d), EXTRACT(QUARTER FROM d), EXTRACT(MONTH FROM d)
FROM generate_series(DATE '2016-01-01', DATE '2025-12-31', INTERVAL '1 day') AS d;

CREATE TABLE fact_sales (
    order_key BIGINT NOT NULL,
    line_number INT NOT NULL,
    order_date DATE NOT NULL REFERENCES dim_date,
    delivery_date DATE NOT NULL,
    customer_key INT NOT NULL REFERENCES dim_customer,
    store_key INT NOT NULL REFERENCES dim_store,
    product_key INT NOT NULL REFERENCES dim_product,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(14,6) NOT NULL,
    net_price NUMERIC(14,6) NOT NULL CHECK (net_price >= 0),
    unit_cost NUMERIC(14,6) NOT NULL CHECK (unit_cost >= 0),
    currency_code TEXT NOT NULL,
mkdir -p sql src
cat > sql/01_schema.sql <<'EOF'
DROP TABLE IF EXISTS fact_sales, dim_customer, dim_product, dim_store, dim_date;

CREATE TABLE dim_customer (
    customer_key INT PRIMARY KEY,
    gender TEXT NOT NULL, age INT NOT NULL, city TEXT NOT NULL,
    state TEXT NOT NULL, country TEXT NOT NULL,
    country_full TEXT NOT NULL, continent TEXT NOT NULL
);
CREATE TABLE dim_product (
    product_key INT PRIMARY KEY,
    product_name TEXT NOT NULL, brand TEXT NOT NULL,
    category TEXT NOT NULL, subcategory TEXT NOT NULL,
    cost NUMERIC(14,6) NOT NULL, price NUMERIC(14,6) NOT NULL
);
CREATE TABLE dim_store (
    store_key INT PRIMARY KEY,
    country_code TEXT NOT NULL, country_name TEXT NOT NULL, state TEXT NOT NULL,
    open_date DATE NOT NULL, close_date DATE, status TEXT
);
CREATE TABLE dim_date (
    date_day DATE PRIMARY KEY,
    year INT NOT NULL, quarter INT NOT NULL, month INT NOT NULL
);
INSERT INTO dim_date
SELECT d::date, EXTRACT(YEAR FROM d), EXTRACT(QUARTER FROM d), EXTRACT(MONTH FROM d)
FROM generate_series(DATE '2016-01-01', DATE '2025-12-31', INTERVAL '1 day') AS d;

CREATE TABLE fact_sales (
    order_key BIGINT NOT NULL,
    line_number INT NOT NULL,
    order_date DATE NOT NULL REFERENCES dim_date,
    delivery_date DATE NOT NULL,
    customer_key INT NOT NULL REFERENCES dim_customer,
    store_key INT NOT NULL REFERENCES dim_store,
    product_key INT NOT NULL REFERENCES dim_product,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(14,6) NOT NULL,
    net_price NUMERIC(14,6) NOT NULL CHECK (net_price >= 0),
    unit_cost NUMERIC(14,6) NOT NULL CHECK (unit_cost >= 0),
    currency_code TEXT NOT NULL,
    exchange_rate NUMERIC(14,6) NOT NULL,
    PRIMARY KEY (order_key, line_number)
);
