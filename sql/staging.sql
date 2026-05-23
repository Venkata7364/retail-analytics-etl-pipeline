CREATE DATABASE IF NOT EXISTS RETAIL_DB;
CREATE SCHEMA IF NOT EXISTS RAW;
CREATE SCHEMA IF NOT EXISTS ANALYTICS;
CREATE WAREHOUSE IF NOT EXISTS ETL_WH
  WAREHOUSE_SIZE = XSMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE;

USE DATABASE RETAIL_DB;
USE SCHEMA RAW;

CREATE OR REPLACE FILE FORMAT RETAIL_CSV_FORMAT
  TYPE = CSV
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  NULL_IF = ('', 'NULL', 'null');

CREATE OR REPLACE FILE FORMAT RETAIL_JSON_FORMAT
  TYPE = JSON
  STRIP_OUTER_ARRAY = FALSE;

CREATE OR REPLACE TABLE RAW_ORDERS (
  order_id STRING,
  customer_id STRING,
  product_id STRING,
  order_date DATE,
  quantity NUMBER,
  unit_price NUMBER(10, 2),
  region STRING
);

CREATE OR REPLACE TABLE RAW_CUSTOMERS (
  customer_id STRING,
  customer_name STRING,
  email STRING,
  region STRING,
  signup_date DATE
);

CREATE OR REPLACE TABLE RAW_PAYMENTS (
  payment_id STRING,
  order_id STRING,
  payment_method STRING,
  payment_status STRING,
  payment_date DATE
);

CREATE OR REPLACE TABLE RAW_SHIPMENTS (
  shipment_id STRING,
  order_id STRING,
  shipment_status STRING,
  ship_date DATE,
  delivery_date DATE
);

CREATE OR REPLACE TABLE RAW_PRODUCTS (
  product_id STRING,
  product_name STRING,
  category STRING,
  brand STRING,
  cost NUMBER(10, 2)
);

-- Create the external stage manually after configuring a Snowflake storage integration.
-- Example:
-- CREATE OR REPLACE STAGE RETAIL_S3_STAGE
--   URL = 's3://retail-etl-project-bucket/'
--   STORAGE_INTEGRATION = RETAIL_S3_INTEGRATION;
