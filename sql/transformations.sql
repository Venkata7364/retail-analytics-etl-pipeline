USE DATABASE RETAIL_DB;

CREATE SCHEMA IF NOT EXISTS ANALYTICS;

CREATE OR REPLACE TABLE ANALYTICS.DIM_CUSTOMERS AS
SELECT
  customer_id,
  INITCAP(customer_name) AS customer_name,
  LOWER(email) AS email,
  INITCAP(region) AS region,
  signup_date
FROM RAW.RAW_CUSTOMERS
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY signup_date DESC) = 1;

CREATE OR REPLACE TABLE ANALYTICS.DIM_PRODUCTS AS
SELECT
  product_id,
  INITCAP(product_name) AS product_name,
  INITCAP(category) AS category,
  INITCAP(brand) AS brand,
  cost
FROM RAW.RAW_PRODUCTS
QUALIFY ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY product_id) = 1;

CREATE OR REPLACE TABLE ANALYTICS.FACT_SALES AS
SELECT
  o.order_id,
  o.customer_id,
  o.product_id,
  p.payment_id,
  s.shipment_id,
  o.order_date,
  p.payment_date,
  s.ship_date,
  s.delivery_date,
  o.region,
  o.quantity,
  o.unit_price,
  o.quantity * o.unit_price AS gross_revenue,
  dp.cost * o.quantity AS estimated_cost,
  (o.quantity * o.unit_price) - (dp.cost * o.quantity) AS estimated_margin,
  p.payment_method,
  p.payment_status,
  s.shipment_status
FROM RAW.RAW_ORDERS o
LEFT JOIN RAW.RAW_PAYMENTS p ON o.order_id = p.order_id
LEFT JOIN RAW.RAW_SHIPMENTS s ON o.order_id = s.order_id
LEFT JOIN ANALYTICS.DIM_PRODUCTS dp ON o.product_id = dp.product_id
WHERE o.order_id IS NOT NULL
  AND o.customer_id IS NOT NULL
  AND o.product_id IS NOT NULL
  AND p.payment_status = 'Completed';
