from __future__ import annotations

import pendulum
from airflow.decorators import dag, task

from scripts.extract import extract_local_sources
from scripts.load import load_raw_files_to_s3, load_s3_files_to_snowflake
from scripts.quality import run_local_quality_checks, run_snowflake_quality_checks
from scripts.transform import run_snowflake_transformations


@dag(
    dag_id="retail_analytics_etl_pipeline",
    description="Daily retail ETL pipeline from local/API-style sources to S3, Snowflake, and analytics tables.",
    schedule_interval="@daily",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"owner": "data-engineering", "retries": 2},
    tags=["retail", "s3", "snowflake", "analytics"],
)
def retail_analytics_etl_pipeline():
    @task
    def extract_data() -> dict[str, str]:
        return extract_local_sources()

    @task
    def data_quality_checks(extracted_files: dict[str, str]) -> dict[str, int]:
        return run_local_quality_checks(extracted_files)

    @task
    def upload_to_s3(extracted_files: dict[str, str]) -> dict[str, str]:
        return load_raw_files_to_s3(extracted_files)

    @task
    def load_to_snowflake(s3_keys: dict[str, str]) -> dict[str, int]:
        return load_s3_files_to_snowflake(s3_keys)

    @task
    def run_transformations() -> str:
        return run_snowflake_transformations()

    @task
    def validate_analytics_tables() -> dict[str, int]:
        return run_snowflake_quality_checks()

    @task
    def notify_success(validation_summary: dict[str, int]) -> str:
        return f"Retail ETL completed successfully: {validation_summary}"

    extracted = extract_data()
    local_checks = data_quality_checks(extracted)
    s3_keys = upload_to_s3(extracted)
    snowflake_loads = load_to_snowflake(s3_keys)
    transformed = run_transformations()
    analytics_checks = validate_analytics_tables()

    local_checks >> s3_keys
    snowflake_loads >> transformed >> analytics_checks
    notify_success(analytics_checks)


retail_analytics_etl_pipeline()
