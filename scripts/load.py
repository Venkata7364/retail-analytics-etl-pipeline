from __future__ import annotations

from pathlib import Path

from scripts.config import SQL_DIR, get_aws_config, get_snowflake_config


TABLE_MAP = {
    "orders": "RAW_ORDERS",
    "customers": "RAW_CUSTOMERS",
    "payments": "RAW_PAYMENTS",
    "shipments": "RAW_SHIPMENTS",
    "products": "RAW_PRODUCTS",
}


def load_raw_files_to_s3(extracted_files: dict[str, str]) -> dict[str, str]:
    import boto3

    aws_config = get_aws_config()
    s3_client = boto3.client("s3", region_name=aws_config.region)
    uploaded_keys: dict[str, str] = {}

    for dataset, local_path in extracted_files.items():
        path = Path(local_path)
        key = f"{aws_config.raw_prefix}/{dataset}/{path.name}"
        s3_client.upload_file(str(path), aws_config.bucket, key)
        uploaded_keys[dataset] = key

    return uploaded_keys


def _snowflake_connection():
    import snowflake.connector

    config = get_snowflake_config()
    return snowflake.connector.connect(
        account=config.account,
        user=config.user,
        password=config.password,
        role=config.role,
        warehouse=config.warehouse,
        database=config.database,
        schema=config.schema,
    )


def execute_sql_file(filename: str) -> None:
    sql_text = (SQL_DIR / filename).read_text(encoding="utf-8")
    with _snowflake_connection() as connection:
        with connection.cursor() as cursor:
            for statement in [part.strip() for part in sql_text.split(";") if part.strip()]:
                cursor.execute(statement)


def load_s3_files_to_snowflake(s3_keys: dict[str, str]) -> dict[str, int]:
    execute_sql_file("staging.sql")
    config = get_snowflake_config()
    load_counts: dict[str, int] = {}

    with _snowflake_connection() as connection:
        with connection.cursor() as cursor:
            for dataset, s3_key in s3_keys.items():
                table_name = TABLE_MAP[dataset]
                file_format = "RETAIL_JSON_FORMAT" if s3_key.endswith(".jsonl") else "RETAIL_CSV_FORMAT"
                cursor.execute(
                    f"""
                    COPY INTO {table_name}
                    FROM @{config.stage}/{s3_key}
                    FILE_FORMAT = (FORMAT_NAME = {file_format})
                    ON_ERROR = 'ABORT_STATEMENT'
                    """
                )
                load_counts[dataset] = cursor.rowcount

    return load_counts
