-- Q1: Is revenue increasing or decreasing? (2016 is a partial year)
WITH yearly AS (
    SELECT EXTRACT(YEAR FROM order_date) AS year,
           SUM(quantity * net_price) AS revenue,
           COUNT(DISTINCT order_key) AS orders
    FROM fact_sales
    GROUP BY 1
)
SELECT year, ROUND(revenue) AS revenue, orders,
       ROUND(revenue / orders, 2) AS avg_order_value,
       ROUND(100 * (revenue / LAG(revenue) OVER (ORDER BY year) - 1), 1) AS yoy_growth_pct
FROM yearly
ORDER BY year;

-- Q2: Which categories drove the 2024 decline?
WITH cat AS (
    SELECT p.category,
           SUM(f.quantity * f.net_price)
               FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2023) AS rev_2023,
           SUM(f.quantity * f.net_price)
               FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2024) AS rev_2024
    FROM fact_sales f
    JOIN dim_product p USING (product_key)
    GROUP BY p.category
)
SELECT category, ROUND(rev_2023) AS rev_2023, ROUND(rev_2024) AS rev_2024,
       ROUND(rev_2024 - rev_2023) AS change,
       ROUND(100 * (rev_2024 - rev_2023) / rev_2023, 1) AS change_pct,
       ROUND(100 * (rev_2024 - rev_2023)
             / SUM(rev_2024 - rev_2023) OVER (), 1) AS share_of_drop_pct
FROM cat
ORDER BY change;

-- Q3: Top-20%-revenue products with below-average margin (all years)
WITH product_perf AS (
    SELECT p.product_name, p.category,
           SUM(f.quantity * f.net_price) AS revenue,
           SUM(f.quantity * (f.net_price - f.unit_cost)) AS profit
    FROM fact_sales f
    JOIN dim_product p USING (product_key)
    GROUP BY p.product_key, p.product_name, p.category
),
ranked AS (
    SELECT *, 100 * profit / revenue AS margin_pct,
           100 * SUM(profit) OVER () / SUM(revenue) OVER () AS company_margin_pct,
           NTILE(5) OVER (ORDER BY revenue DESC) AS revenue_group
    FROM product_perf
)
SELECT product_name, category, ROUND(revenue) AS revenue, ROUND(profit) AS profit,
       ROUND(margin_pct, 1) AS margin_pct,
       ROUND(company_margin_pct, 1) AS company_margin_pct
FROM ranked
WHERE revenue_group = 1 AND margin_pct < company_margin_pct
ORDER BY margin_pct
LIMIT 10;

-- Q4: Which store countries declined most in 2024?
SELECT s.country_name,
       ROUND(SUM(f.quantity * f.net_price)
           FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2023)) AS rev_2023,
       ROUND(SUM(f.quantity * f.net_price)
           FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2024)) AS rev_2024,
       ROUND(100 * (SUM(f.quantity * f.net_price)
               FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2024)
           / SUM(f.quantity * f.net_price)
               FILTER (WHERE EXTRACT(YEAR FROM f.order_date) = 2023) - 1), 1) AS change_pct
FROM fact_sales f
JOIN dim_store s USING (store_key)
GROUP BY s.country_name
ORDER BY change_pct;

-- Q5: RFM customer segments (as of 2025-12-31)
WITH customer AS (
    SELECT customer_key,
           DATE '2025-12-31' - MAX(order_date) AS recency_days,
           COUNT(DISTINCT order_key) AS frequency,
           SUM(quantity * net_price) AS monetary
    FROM fact_sales
    GROUP BY customer_key
),
scored AS (
    SELECT *,
           NTILE(3) OVER (ORDER BY recency_days DESC, customer_key) AS r,
           NTILE(3) OVER (ORDER BY monetary, customer_key) AS m
    FROM customer
),
segmented AS (
    SELECT *,
           CASE
               WHEN r = 3 AND m = 3 AND frequency > 1 THEN '1. Champions'
               WHEN r = 1 AND m = 3 THEN '2. High value, inactive'
               WHEN frequency > 1 THEN '3. Other repeat buyers'
               ELSE '4. Other one-time buyers'
           END AS segment
    FROM scored
)
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary)) AS revenue,
       ROUND(100 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_share_pct,
       ROUND(AVG(recency_days)) AS avg_days_since_order
FROM segmented
GROUP BY segment
ORDER BY segment;
