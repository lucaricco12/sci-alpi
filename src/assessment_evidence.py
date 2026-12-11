"""Offline integrity check for the prepared course evidence appendix.

Hashes establish which saved work is illustrated, not a grade or source truth.
No PDF-rendering, browser, database or web dependency is needed to check it.
"""
import hashlib
import json
from pathlib import Path

PDF = "docs/assessment_appendix_group_4.pdf"
RECEIPT = "data/config/assessment_appendix_20261211.json"
INPUTS = (
    "data/config/course_handover_20261211.json",
    "data/config/postgresql_verification_20261211.json",
    "data/processed/postgresql_query_results.json",
    "data/processed/resorts_features.csv", "data/processed/resorts_snow_roster.csv",
    "data/processed/resorts_repair_audit.csv", "data/processed/final_country_prices.csv",
    "data/processed/final_model_metrics.csv", "data/processed/final_affordability_hours.csv",
    "data/processed/price_sensitivity_models.csv", "data/processed/price_sensitivity_coefficients.csv",
    "data/processed/price_sensitivity_heldout_predictions.csv",
    "data/processed/meteoswiss_station_winters.csv",
    "data/processed/sq5_chi_squared_results.csv",
    "data/processed/cerra_land_v2_winter_2025/model_metrics.csv",
    "docs/ai_log.md", "docs/ai_reflection_for_slides.md",
    "docs/figures/price_by_country_boxplot.png", "docs/figures/snow_measured_before_after.png",
    "docs/evidence/collection_snapshot.html", "docs/evidence/collection_snapshot.png",
    "docs/evidence/postgresql_snapshot.html", "docs/evidence/postgresql_snapshot.png",
    "data/config/assessment_snapshot_sources_20261211.json",
    "src/skiresort_parser.py", "src/price_sensitivity.py",
    "src/cerra_v2_winter_review.py", "src/build_assessment_appendix.py",
    "src/assessment_evidence.py", "notebooks/05.2_postgresql_database.ipynb",
    "notebooks/08_closures_chi_squared.ipynb",
)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def saved_review(root):
    root = Path(root)
    receipt_path = root / RECEIPT
    if not receipt_path.exists():
        return None
    receipt = json.loads(receipt_path.read_text())
    if receipt.get("pdf") != PDF or receipt.get("pages") != 8:
        raise ValueError("Unexpected assessment appendix identity/page count.")
    if set(receipt.get("source_sha256", {})) != set(INPUTS):
        raise ValueError("Assessment appendix source inventory is incomplete.")
    for name, expected in receipt["source_sha256"].items():
        if not (root/name).is_file() or digest(root/name) != expected:
            raise ValueError("Assessment appendix source changed; rebuild it: " + name)
    if not (root/PDF).is_file() or digest(root/PDF) != receipt.get("pdf_sha256"):
        raise ValueError("Assessment appendix PDF changed or is missing.")
    return receipt
