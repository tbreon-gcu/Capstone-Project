import pandas as pd

from app.services.compare_service import compare_dataframes


def test_detects_matching_rows_correctly():
    actual = pd.DataFrame({"student_id": [1001, 1002], "raw_score": [80, 90]})
    expected = pd.DataFrame({"student_id": [1001, 1002], "raw_score": [80, 90]})
    result = compare_dataframes(actual, expected)
    assert result.total_mismatches == 0


def test_detects_value_mismatches():
    actual = pd.DataFrame({"student_id": [1001], "raw_score": [80]})
    expected = pd.DataFrame({"student_id": [1001], "raw_score": [81]})
    result = compare_dataframes(actual, expected)
    assert any(d.issue_type == "value_mismatch" for d in result.discrepancies)


def test_detects_missing_columns():
    actual = pd.DataFrame({"student_id": [1001]})
    expected = pd.DataFrame({"student_id": [1001], "raw_score": [80]})
    result = compare_dataframes(actual, expected)
    assert any(d.issue_type == "missing_column" for d in result.discrepancies)


def test_detects_row_count_mismatch():
    actual = pd.DataFrame({"student_id": [1001, 1002]})
    expected = pd.DataFrame({"student_id": [1001]})
    result = compare_dataframes(actual, expected)
    assert any(d.issue_type == "row_count_mismatch" for d in result.discrepancies)


def test_detects_rawscore_derived_total_mismatch():
    actual = pd.DataFrame({"rawscore": ["01011"], "total_score": [2]})
    expected = pd.DataFrame({"rawscore": ["01011"], "total_score": [2]})
    result = compare_dataframes(actual, expected)
    assert any(d.issue_type == "derived_total_mismatch" for d in result.discrepancies)


def test_detects_pattern_mismatches_with_rules():
    actual = pd.DataFrame({"student_id": ["10A1"], "rawscore": ["01011"]})
    expected = pd.DataFrame({"student_id": ["1001"], "rawscore": ["01011"]})
    rules = [{"column": "student_id", "pattern": r"^[0-9]{4}$", "message": "4 digits required"}]
    result = compare_dataframes(actual, expected, regex_rules=rules)
    assert any(d.issue_type == "pattern_mismatch" for d in result.discrepancies)


def test_detects_pattern_rule_missing_column():
    actual = pd.DataFrame({"student_id": ["1001"]})
    expected = pd.DataFrame({"student_id": ["1001"]})
    rules = [{"column": "rawscore", "pattern": r"^[01]+$"}]
    result = compare_dataframes(actual, expected, regex_rules=rules)
    assert any(d.issue_type == "pattern_rule_missing_column" for d in result.discrepancies)
