USE DATABASE RETAIL_DB;

CREATE OR REPLACE TABLE ANALYTICS.DAILY_REVENUE AS
SELECT
  order_date,
  COUNT(DISTINCT order_id) AS orders,
  COUNT(DISTINCT customer_id) AS customers,
  SUM(quantity) AS units_sold,
  SUM(gross_revenue) AS revenue,
  SUM(estimated_margin) AS estimated_margin
FROM ANALYTICS.FACT_SALES
GROUP BY order_date;

CREATE OR REPLACE TABLE ANALYTICS.PRODUCT_PERFORMANCE AS
SELECT
  p.product_id,
  p.product_name,
  p.category,
  p.brand,
  SUM(f.quantity) AS units_sold,
  SUM(f.gross_revenue) AS revenue,
  SUM(f.estimated_margin) AS estimated_margin
FROM ANALYTICS.FACT_SALES f
JOIN ANALYTICS.DIM_PRODUCTS p ON f.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category, p.brand;

CREATE OR REPLACE TABLE ANALYTICS.REGION_SALES AS
SELECT
  region,
  COUNT(DISTINCT order_id) AS orders,
  COUNT(DISTINCT customer_id) AS customers,
  SUM(quantity) AS units_sold,
  SUM(gross_revenue) AS revenue
FROM ANALYTICS.FACT_SALES
GROUP BY region;

CREATE OR REPLACE TABLE ANALYTICS.CUSTOMER_INSIGHTS AS
SELECT
  c.customer_id,
  c.customer_name,
  c.region,
  COUNT(DISTINCT f.order_id) AS lifetime_orders,
  SUM(f.gross_revenue) AS lifetime_revenue,
  MIN(f.order_date) AS first_order_date,
  MAX(f.order_date) AS latest_order_date,
  CASE WHEN COUNT(DISTINCT f.order_id) > 1 THEN TRUE ELSE FALSE END AS is_repeat_customer
FROM ANALYTICS.DIM_CUSTOMERS c
LEFT JOIN ANALYTICS.FACT_SALES f ON c.customer_id = f.customer_id
GROUP BY c.customer_id, c.customer_name, c.region;
