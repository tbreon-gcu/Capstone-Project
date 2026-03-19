import re

import pandas as pd


def _to_snake_case(value: str) -> str:
    value = re.sub(r"[^0-9a-zA-Z]+", "_", value.strip())
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    return value.lower().strip("_")


def _maybe_convert_numeric(column: str, value):
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned == "":
            return cleaned
        if column in {"rawscore", "raw_score"} and re.fullmatch(r"[01]+", cleaned):
            return cleaned
        if re.fullmatch(r"[+-]?\d+", cleaned):
            return int(cleaned)
        if re.fullmatch(r"[+-]?(\d+\.\d*|\.\d+)", cleaned):
            return float(cleaned)
        return cleaned
    return value


def transform_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    transformed = df.copy()
    transformed.columns = [_to_snake_case(str(col)) for col in transformed.columns]

    for column in transformed.columns:
        transformed[column] = transformed[column].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )
        transformed[column] = transformed[column].apply(
            lambda value, col=column: _maybe_convert_numeric(col, value)
        )

    return transformed
