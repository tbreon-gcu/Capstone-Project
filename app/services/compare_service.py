import re

import pandas as pd

from app.models.result_models import ComparisonResult, DiscrepancyRecord
from app.services.rule_service import load_program_rules


NULLISH = {None, "", "nan", "NaN", "<NA>"}


def _normalize(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text in NULLISH:
        return None
    return text


def _binary_sum(value) -> int | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if text == "":
        return None
    if text.isdigit() and set(text).issubset({"0", "1"}):
        return sum(int(ch) for ch in text)
    return None


def _add_rawscore_total_discrepancies(df: pd.DataFrame, label: str) -> list[DiscrepancyRecord]:
    discrepancies: list[DiscrepancyRecord] = []
    rawscore_col = "rawscore" if "rawscore" in df.columns else "raw_score" if "raw_score" in df.columns else None
    if rawscore_col is None or "total_score" not in df.columns:
        return discrepancies

    for row_idx, row in df.iterrows():
        derived_total = _binary_sum(row[rawscore_col])
        if derived_total is None:
            continue
        provided_total = _normalize(row["total_score"])
        try:
            provided_numeric = int(str(provided_total)) if provided_total is not None else None
        except ValueError:
            provided_numeric = None
        if provided_numeric != derived_total:
            discrepancies.append(
                DiscrepancyRecord(
                    row_number=row_idx + 1,
                    column_name=f"total_score ({label})",
                    actual_value=str(provided_total) if provided_total is not None else None,
                    expected_value=str(derived_total),
                    issue_type="derived_total_mismatch",
                )
            )
    return discrepancies


def _add_pattern_discrepancies(
    df: pd.DataFrame,
    rules: list[dict],
    label: str,
) -> list[DiscrepancyRecord]:
    discrepancies: list[DiscrepancyRecord] = []
    for rule in rules:
        column = str(rule["column"])
        pattern = str(rule["pattern"])
        message = str(rule.get("message", f"value must match regex: {pattern}"))
        if column not in df.columns:
            discrepancies.append(
                DiscrepancyRecord(
                    row_number=0,
                    column_name=f"{column} ({label})",
                    actual_value=None,
                    expected_value=pattern,
                    issue_type="pattern_rule_missing_column",
                )
            )
            continue

        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            raise ValueError(f"Invalid regex pattern for column '{column}': {exc}") from exc

        for row_idx, row in df.iterrows():
            value = _normalize(row[column])
            if value is None:
                continue
            if compiled.fullmatch(str(value)) is None:
                discrepancies.append(
                    DiscrepancyRecord(
                        row_number=row_idx + 1,
                        column_name=f"{column} ({label})",
                        actual_value=str(value),
                        expected_value=message,
                        issue_type="pattern_mismatch",
                    )
                )
    return discrepancies


def compare_dataframes(
    actual_df: pd.DataFrame,
    expected_df: pd.DataFrame,
    program: str | None = None,
    regex_rules: list[dict] | None = None,
) -> ComparisonResult:
    rules = regex_rules if regex_rules is not None else load_program_rules(program)
    discrepancies: list[DiscrepancyRecord] = []
    discrepancies.extend(_add_pattern_discrepancies(actual_df, rules, label="actual"))
    discrepancies.extend(_add_rawscore_total_discrepancies(actual_df, label="actual"))
    discrepancies.extend(_add_rawscore_total_discrepancies(expected_df, label="expected"))

    if len(actual_df) != len(expected_df):
        discrepancies.append(
            DiscrepancyRecord(
                row_number=0,
                column_name="*",
                actual_value=str(len(actual_df)),
                expected_value=str(len(expected_df)),
                issue_type="row_count_mismatch",
            )
        )

    missing_columns = [col for col in expected_df.columns if col not in actual_df.columns]
    for col in missing_columns:
        discrepancies.append(
            DiscrepancyRecord(
                row_number=0,
                column_name=col,
                actual_value=None,
                expected_value="present",
                issue_type="missing_column",
            )
        )

    shared_columns = [col for col in expected_df.columns if col in actual_df.columns]
    compare_len = min(len(actual_df), len(expected_df))

    for row_idx in range(compare_len):
        for col in shared_columns:
            actual_value = _normalize(actual_df.iloc[row_idx][col])
            expected_value = _normalize(expected_df.iloc[row_idx][col])
            if actual_value != expected_value:
                discrepancies.append(
                    DiscrepancyRecord(
                        row_number=row_idx + 1,
                        column_name=col,
                        actual_value=actual_value,
                        expected_value=expected_value,
                        issue_type="value_mismatch",
                    )
                )

    if len(actual_df) > len(expected_df):
        for row_idx in range(len(expected_df), len(actual_df)):
            discrepancies.append(
                DiscrepancyRecord(
                    row_number=row_idx + 1,
                    column_name="*",
                    actual_value="present",
                    expected_value="missing",
                    issue_type="unexpected_row",
                )
            )

    total_rows = max(len(actual_df), len(expected_df))
    return ComparisonResult(
        total_rows_actual=len(actual_df),
        total_rows_expected=len(expected_df),
        total_mismatches=len(discrepancies),
        total_passes=max(total_rows - len(discrepancies), 0),
        discrepancies=discrepancies,
    )
