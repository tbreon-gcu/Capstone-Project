import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.models.run_models import ValidationRun
from app.models.result_models import ComparisonResult
from app.services.file_service import REPORT_DIR


def create_reports(run: ValidationRun, comparison_result: ComparisonResult, rows_processed: int) -> ValidationRun:
    run_report_dir = REPORT_DIR / run.run_id
    run_report_dir.mkdir(parents=True, exist_ok=True)

    discrepancy_csv = run_report_dir / "discrepancies.csv"
    summary_json = run_report_dir / "summary.json"

    discrepancy_rows = [record.model_dump() for record in comparison_result.discrepancies]
    pd.DataFrame(
        discrepancy_rows,
        columns=["row_number", "column_name", "actual_value", "expected_value", "issue_type"],
    ).to_csv(discrepancy_csv, index=False)

    run.status = "completed"
    run.completed_at = datetime.utcnow()
    run.rows_processed = rows_processed
    run.total_mismatches = comparison_result.total_mismatches
    run.total_passes = comparison_result.total_passes
    run.report_csv_path = str(discrepancy_csv)
    run.summary_json_path = str(summary_json)
    run.discrepancy_preview = discrepancy_rows[:200]

    summary_payload = {
        "run_id": run.run_id,
        "status": run.status,
        "rows_processed": run.rows_processed,
        "total_mismatches": run.total_mismatches,
        "total_passes": run.total_passes,
        "input_filename": run.input_filename,
        "expected_filename": run.expected_filename,
        "file_type": run.file_type,
        "program": run.program,
    }
    summary_json.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    return run
