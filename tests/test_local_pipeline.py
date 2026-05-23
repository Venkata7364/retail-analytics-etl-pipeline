from pathlib import Path

from scripts.extract import extract_local_sources
from scripts.quality import run_local_quality_checks


def test_extract_local_sources_and_quality_checks(tmp_path: Path) -> None:
    extracted_files = extract_local_sources(tmp_path)

    assert set(extracted_files) == {"orders", "customers", "payments", "shipments", "products"}
    assert all(Path(path).exists() for path in extracted_files.values())

    summary = run_local_quality_checks(extracted_files)

    assert summary["orders"] == 8
    assert summary["customers"] == 6
    assert summary["products"] == 5
