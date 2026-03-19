import pandas as pd

from app.services.transform_service import transform_dataframe


def test_transform_converts_numeric_like_fields_without_pandas_errors():
    df = pd.DataFrame(
        {
            "Student ID": ["1001", "1002"],
            "raw_score": ["082", "75"],
            "test_code": ["MATH", "READ"],
        }
    )
    result = transform_dataframe(df)
    assert list(result.columns) == ["student_id", "raw_score", "test_code"]
    assert result["student_id"].tolist() == [1001, 1002]
    assert result["raw_score"].tolist() == [82, 75]
    assert result["test_code"].tolist() == ["MATH", "READ"]


def test_transform_keeps_binary_rawscore_as_string():
    df = pd.DataFrame(
        {
            "rawscore": ["0101", "1110"],
            "total score": ["2", "3"],
        }
    )
    result = transform_dataframe(df)
    assert result["rawscore"].tolist() == ["0101", "1110"]
    assert result["total_score"].tolist() == [2, 3]
