# Retail Analytics ETL Pipeline

Production-style retail data engineering project using Apache Airflow, AWS S3, Snowflake, SQL transformations, Docker, and BI-ready analytics tables.

## Business Goal

A retail company receives daily orders, customers, products, payments, and shipment data. This pipeline lands the raw files in S3, loads them into Snowflake, validates data quality, transforms raw records into fact and dimension tables, and exposes analytics tables for Power BI or Tableau.

## Architecture

```text
Data Sources
CSV / JSON
    |
    v
AWS S3 Raw Layer
    |
    v
Apache Airflow DAG
    |
    +--> Data Quality Checks
    |
    v
Snowflake RAW Schema
    |
    v
SQL Transformations
    |
    v
Snowflake ANALYTICS Schema
    |
    v
Power BI / Tableau
```

## Repository Structure

```text
.
├── dags/
│   └── retail_pipeline_dag.py
├── scripts/
│   ├── config.py
│   ├── extract.py
│   ├── load.py
│   ├── quality.py
│   └── transform.py
├── sql/
│   ├── staging.sql
│   ├── transformations.sql
│   └── analytics.sql
├── data/
│   ├── orders.csv
│   ├── customers.csv
│   ├── payments.csv
│   ├── shipments.csv
│   └── products.json
├── docs/
│   └── dashboard_metrics.md
├── tests/
│   └── test_local_pipeline.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Pipeline Flow

1. Extract sample retail data from CSV and JSON files.
2. Normalize column names and convert product JSON to JSON Lines.
3. Run local data quality checks for required columns, nulls, duplicates, and empty files.
4. Upload normalized raw files to `s3://<bucket>/raw/<dataset>/`.
5. Load S3 files into Snowflake raw tables with `COPY INTO`.
6. Build `DIM_CUSTOMERS`, `DIM_PRODUCTS`, and `FACT_SALES`.
7. Build BI-ready tables for daily revenue, product performance, customer insights, and regional sales.
8. Run Snowflake quality checks on analytics tables.

## Prerequisites

- Python 3.10
- Docker Desktop
- AWS account with an S3 bucket and IAM credentials
- Snowflake account, database, warehouse, schema, and stage
- Power BI or Tableau for dashboards

## Local Setup

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

The dependency pins intentionally use versions that were available by January 2023:

- Apache Airflow `2.5.1`
- pandas `1.5.3`
- boto3 `1.26.50`
- Snowflake Connector for Python `3.0.0`
- python-dotenv `0.21.1`
- pytest `7.2.1`

Create your environment file:

```bash
copy .env.example .env
```

Update `.env` with your AWS and Snowflake values.

## Validate Sample Data Locally

```bash
python -m scripts.extract
pytest
```

This validates the local extract and quality-check layers without connecting to AWS or Snowflake.

## Snowflake Setup

Run the SQL in [sql/staging.sql](sql/staging.sql) first. Then create or replace the external stage using a Snowflake storage integration connected to your S3 bucket.

Example stage pattern:

```sql
CREATE OR REPLACE STAGE RETAIL_S3_STAGE
  URL = 's3://retail-etl-project-bucket/'
  STORAGE_INTEGRATION = RETAIL_S3_INTEGRATION;
```

Do not commit AWS keys, Snowflake passwords, or generated `.env` files. Keep local credentials in `.env`, which is ignored by Git.

## Run Airflow with Docker

Start Airflow:

```bash
docker compose up airflow-init
docker compose up
```

Open Airflow at:

```text
http://localhost:8080
```

Default login:

```text
username: admin
password: admin
```

Enable and trigger the `retail_analytics_etl_pipeline` DAG.

## Snowflake Tables

Raw layer:

- `RAW.RAW_ORDERS`
- `RAW.RAW_CUSTOMERS`
- `RAW.RAW_PRODUCTS`
- `RAW.RAW_PAYMENTS`
- `RAW.RAW_SHIPMENTS`

Analytics layer:

- `ANALYTICS.FACT_SALES`
- `ANALYTICS.DIM_CUSTOMERS`
- `ANALYTICS.DIM_PRODUCTS`
- `ANALYTICS.DAILY_REVENUE`
- `ANALYTICS.PRODUCT_PERFORMANCE`
- `ANALYTICS.REGION_SALES`
- `ANALYTICS.CUSTOMER_INSIGHTS`

## Dashboard Ideas

See [docs/dashboard_metrics.md](docs/dashboard_metrics.md) for Power BI and Tableau dashboard pages and KPI recommendations.

## Production Enhancements

- Replace static credentials with AWS IAM roles and Snowflake storage integration.
- Add dbt for modular transformations and lineage.
- Add Slack or email alerts from Airflow.
- Add incremental loads using file metadata and load audit tables.
- Use Snowpipe for near-real-time ingestion.
- Add Great Expectations for richer data quality checks.
