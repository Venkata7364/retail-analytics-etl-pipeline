from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
SQL_DIR = BASE_DIR / "sql"

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

if load_dotenv:
    load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class AwsConfig:
    bucket: str
    raw_prefix: str
    region: str


@dataclass(frozen=True)
class SnowflakeConfig:
    account: str
    user: str
    password: str
    role: str
    warehouse: str
    database: str
    schema: str
    stage: str


def get_aws_config() -> AwsConfig:
    return AwsConfig(
        bucket=os.environ.get("S3_BUCKET", "retail-etl-project-bucket"),
        raw_prefix=os.environ.get("S3_RAW_PREFIX", "raw").strip("/"),
        region=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
    )


def get_snowflake_config() -> SnowflakeConfig:
    return SnowflakeConfig(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        role=os.environ.get("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
        warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "ETL_WH"),
        database=os.environ.get("SNOWFLAKE_DATABASE", "RETAIL_DB"),
        schema=os.environ.get("SNOWFLAKE_SCHEMA", "RAW"),
        stage=os.environ.get("SNOWFLAKE_STAGE", "RETAIL_S3_STAGE"),
    )
