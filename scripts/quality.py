from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.load import _snowflake_connection


REQUIRED_COLUMNS = {
    "orders": ["order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price"],
    "customers": ["customer_id", "customer_name", "email", "region", "signup_date"],
    "payments": ["payment_id", "order_id", "payment_method", "payment_status", "payment_date"],
    "shipments": ["shipment_id", "order_id", "shipment_status", "ship_date", "delivery_date"],
    "products": ["product_id", "product_name", "category", "brand", "cost"],
}


def _read_dataset(path: Path) -> pd.DataFrame:
    if path.suffix == ".jsonl":
        return pd.read_json(path, lines=True)
    return pd.read_csv(path)


def run_local_quality_checks(extracted_files: dict[str, str]) -> dict[str, int]:
    summary: dict[str, int] = {}

    for dataset, local_path in extracted_files.items():
        frame = _read_dataset(Path(local_path))
        missing_columns = set(REQUIRED_COLUMNS[dataset]) - set(frame.columns)
        if missing_columns:
            raise ValueError(f"{dataset} is missing columns: {sorted(missing_columns)}")
        if frame.empty:
            raise ValueError(f"{dataset} has no rows")

        duplicate_count = int(frame.duplicated().sum())
        null_count = int(frame[REQUIRED_COLUMNS[dataset]].isna().sum().sum())
        if duplicate_count:
            raise ValueError(f"{dataset} contains {duplicate_count} duplicate rows")
        if null_count:
            raise ValueError(f"{dataset} contains {null_count} null values in required columns")

        summary[dataset] = len(frame)

    return summary


def run_snowflake_quality_checks() -> dict[str, int]:
    checks = {
        "fact_sales_rows": "SELECT COUNT(*) FROM ANALYTICS.FACT_SALES",
        "daily_revenue_rows": "SELECT COUNT(*) FROM ANALYTICS.DAILY_REVENUE",
        "product_performance_rows": "SELECT COUNT(*) FROM ANALYTICS.PRODUCT_PERFORMANCE",
    }
    results: dict[str, int] = {}

    with _snowflake_connection() as connection:
        with connection.cursor() as cursor:
            for check_name, sql in checks.items():
                cursor.execute(sql)
                count = cursor.fetchone()[0]
                if count == 0:
                    raise ValueError(f"Quality check failed: {check_name} returned zero rows")
                results[check_name] = int(count)

    return results
