from pathlib import Path

import pandas as pd
import pytest

from app.services.parser_service import ParserError, parse_file

BASE = Path(__file__).resolve().parent.parent


def test_parse_csv_successfully():
    file_path = BASE / "sample_data" / "input_sample.csv"
    df = parse_file(file_path, file_type="csv")
    assert len(df) == 4
    assert list(df.columns) == ["student_id", "test_code", "rawscore", "total_score"]


def test_parse_fixed_width_successfully():
    file_path = BASE / "sample_data" / "input_sample_fixed_width.txt"
    df = parse_file(file_path, file_type="fixed-width", schema_name="sample_fixed_width_schema")
    assert len(df) == 3
    assert list(df.columns) == ["student_id", "test_code", "rawscore", "total_score"]


def test_parse_fixed_width_fails_cleanly_on_bad_schema():
    file_path = BASE / "sample_data" / "input_sample_fixed_width.txt"
    with pytest.raises(ParserError):
        parse_file(file_path, file_type="fixed-width", schema_name="missing_schema")
