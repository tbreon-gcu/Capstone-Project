import json
from pathlib import Path

import pandas as pd

from app.services.file_service import BASE_DIR

SUPPORTED_EXTENSIONS = {
    "csv": {".csv"},
    "fixed-width": {".txt", ".dat", ".fwf"},
}


class ParserError(ValueError):
    """Raised when parsing fails due to unsupported files or schema issues."""


def parse_file(file_path: Path, file_type: str, schema_name: str | None = None) -> pd.DataFrame:
    if not file_path.exists():
        raise ParserError(f"File does not exist: {file_path}")

    suffix = file_path.suffix.lower()
    allowed = SUPPORTED_EXTENSIONS.get(file_type)
    if not allowed:
        raise ParserError(f"Unsupported parser type: {file_type}")
    if suffix not in allowed:
        raise ParserError(f"File extension '{suffix}' is not allowed for {file_type}")

    if file_type == "csv":
        return pd.read_csv(file_path)

    schema = load_schema(schema_name)
    colspecs = [(field["start"], field["end"]) for field in schema]
    names = [field["name"] for field in schema]
    return pd.read_fwf(file_path, colspecs=colspecs, names=names)


def load_schema(schema_name: str | None) -> list[dict]:
    if not schema_name:
        raise ParserError("A schema name is required for fixed-width parsing")

    schema_path = BASE_DIR / "config" / "schemas" / f"{schema_name}.json"
    if not schema_path.exists():
        raise ParserError(f"Schema not found: {schema_name}")

    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ParserError(f"Invalid schema JSON: {exc}") from exc

    if not isinstance(schema, list) or not schema:
        raise ParserError("Schema must be a non-empty list")

    for field in schema:
        if not all(key in field for key in ("name", "start", "end")):
            raise ParserError("Each schema field must contain name, start, and end")
        if field["start"] >= field["end"]:
            raise ParserError("Schema start must be less than end")

    return schema
