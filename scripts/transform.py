from __future__ import annotations

from scripts.load import execute_sql_file


def run_snowflake_transformations() -> str:
    execute_sql_file("transformations.sql")
    execute_sql_file("analytics.sql")
    return "Snowflake transformations completed"
