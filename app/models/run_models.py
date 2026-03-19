from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ValidationRun(BaseModel):
    run_id: str
    run_name: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    input_filename: str
    expected_filename: str
    file_type: str
    program: Optional[str] = None
    schema_name: Optional[str] = None
    status: str = "running"
    rows_processed: int = 0
    total_mismatches: int = 0
    total_passes: int = 0
    report_csv_path: Optional[str] = None
    summary_json_path: Optional[str] = None
    discrepancy_preview: list[dict] = Field(default_factory=list)
    error_message: Optional[str] = None
