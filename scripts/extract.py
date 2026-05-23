from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from scripts.config import DATA_DIR


SOURCE_FILES = {
    "orders": DATA_DIR / "orders.csv",
    "customers": DATA_DIR / "customers.csv",
    "payments": DATA_DIR / "payments.csv",
    "shipments": DATA_DIR / "shipments.csv",
    "products": DATA_DIR / "products.json",
}


def _clean_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame.columns = [column.strip().lower().replace(" ", "_") for column in frame.columns]
    return frame


def _normalize_json(source: Path, destination: Path) -> None:
    records = json.loads(source.read_text(encoding="utf-8"))
    frame = _clean_columns(pd.DataFrame(records))
    frame.to_json(destination, orient="records", lines=True, date_format="iso")


def _normalize_csv(source: Path, destination: Path) -> None:
    frame = _clean_columns(pd.read_csv(source))
    frame.to_csv(destination, index=False)


def extract_local_sources(processed_dir: Path | None = None) -> dict[str, str]:
    """Normalize source files and return dataset name to local path mapping."""
    output_dir = processed_dir or DATA_DIR / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    extracted_files: dict[str, str] = {}
    for dataset, source_path in SOURCE_FILES.items():
        if not source_path.exists():
            raise FileNotFoundError(f"Missing source file: {source_path}")

        if source_path.suffix == ".json":
            destination = output_dir / f"{dataset}.jsonl"
            _normalize_json(source_path, destination)
        else:
            destination = output_dir / f"{dataset}.csv"
            _normalize_csv(source_path, destination)

        extracted_files[dataset] = str(destination)

    return extracted_files


if __name__ == "__main__":
    print(extract_local_sources())
