from pydantic import BaseModel


class DiscrepancyRecord(BaseModel):
    row_number: int
    column_name: str
    actual_value: str | None
    expected_value: str | None
    issue_type: str


class ComparisonResult(BaseModel):
    total_rows_actual: int
    total_rows_expected: int
    total_mismatches: int
    total_passes: int
    discrepancies: list[DiscrepancyRecord]
