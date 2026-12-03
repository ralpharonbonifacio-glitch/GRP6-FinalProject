from pathlib import Path
import pandas as pd

from src.data_acquisition import load_psa_csv, validate_integration_keys
from src.clean_production import run_production_cleaning_pipeline
from src.clean_area import run_area_cleaning_pipeline
from src.numpy_metrics import run_numpy_metrics_pipeline
from src.integrate import integrate_datasets, write_merge_report
from src.analysis import (
    filter_regional_annual,
    compute_metric_change,
    compute_area_production_relationship,
    write_findings_markdown,
)


def _write_raw_psa_fixture(path: Path, title: str, rows: list[list[str]]) -> None:
    headers = [
        "Ecosystem/Croptype",
        "Geolocation",
        "2016 Annual",
        "2025 Annual",
        "2026 Quarter 1",
    ]
    lines = [
        f'"{title}",,,,',
        ",".join(headers),
        *[",".join(r) for r in rows],
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_full_end_to_end_pipeline_from_raw_psa_format(tmp_path: Path) -> None:
    """Verify full pipeline execution from raw PSA CSV format through Q1-Q3 outputs and reports."""
    raw_dir = tmp_path / "raw"
    processed_dir = tmp_path / "processed"
    docs_dir = tmp_path / "docs"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    prod_raw_path = raw_dir / "prod_raw.csv"
    area_raw_path = raw_dir / "area_raw.csv"

    _write_raw_psa_fixture(
        prod_raw_path,
        "Palay and Corn: Volume of Production in Metric Tons",
        [
            ["Palay", "PHILIPPINES", "17627245", "20000000", "4800000"],
            ["Palay", "..Region III (Central Luzon)", "3300000", "3800000", "950000"],
            ["Corn", "PHILIPPINES", "7218817", "8500000", "2100000"],
            ["Corn", "..Region II (Cagayan Valley)", "1700000", "2050000", "510000"],
        ],
    )
    _write_raw_psa_fixture(
        area_raw_path,
        "Palay and Corn: Area Harvested in Hectares",
        [
            ["Palay", "PHILIPPINES", "4556043", "4800000", "1150000"],
            ["Palay", "..Region III (Central Luzon)", "680000", "730000", "180000"],
            ["Corn", "PHILIPPINES", "2484465", "2600000", "640000"],
            ["Corn", "..Region II (Cagayan Valley)", "420000", "460000", "115000"],
        ],
    )

    # 1. Raw load & key validation
    prod_raw = load_psa_csv(prod_raw_path)
    area_raw = load_psa_csv(area_raw_path)
    raw_report = validate_integration_keys(prod_raw, area_raw, strict=True)
    assert raw_report["match_rate_pct"] == 100.0

    # 2. Production & Area cleaning pipelines
    prod_clean, prod_summary = run_production_cleaning_pipeline(
        raw_path=prod_raw_path,
        output_dir=processed_dir,
    )
    area_clean, area_summary = run_area_cleaning_pipeline(
        raw_path=area_raw_path,
        output_dir=processed_dir,
    )
    assert prod_clean.shape == area_clean.shape
    assert prod_summary["duplicate_keys_after"] == 0
    assert area_summary["duplicate_keys_after"] == 0

    # 3. Vectorized NumPy metrics
    run_numpy_metrics_pipeline(processed_dir=processed_dir)
    yield_path = processed_dir / "yield_2016_2026.csv"
    assert yield_path.exists()
    yield_df = pd.read_csv(yield_path)
    assert len(yield_df) == len(prod_clean)

    # 4. Dataset integration & validation report
    integrated_df, merge_stats = integrate_datasets(prod_clean, area_clean)
    merge_report_path = docs_dir / "merge_validation_report.md"
    write_merge_report(merge_stats, merge_report_path)
    assert merge_report_path.exists()
    assert not integrated_df.empty
    assert {"production_mt", "area_ha", "yield_mt_per_ha"}.issubset(integrated_df.columns)

    # 5. Q1-Q3 analytical tables & findings markdown
    regional_annual, start_year, end_year = filter_regional_annual(integrated_df)
    q1_df = compute_metric_change(regional_annual, "production_mt", start_year, end_year)
    q2_df = compute_metric_change(regional_annual, "area_ha", start_year, end_year)
    q3_df = compute_area_production_relationship(regional_annual, start_year, end_year)

    assert not q1_df.empty
    assert not q2_df.empty
    assert not q3_df.empty

    findings_path = docs_dir / "analysis_findings.md"
    write_findings_markdown(
        q1_df,
        q2_df,
        q3_df,
        start_year=start_year,
        end_year=end_year,
        has_2026_partial=bool((integrated_df["year"] == 2026).any()),
        output_path=findings_path,
    )
    assert findings_path.exists()
    assert "## 1. Production Change by Region and Crop" in findings_path.read_text(encoding="utf-8")
