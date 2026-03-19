import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.models.run_models import ValidationRun

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
REPORT_DIR = DATA_DIR / "reports"
RUNS_DIR = DATA_DIR / "runs"
HISTORY_FILE = RUNS_DIR / "history.json"


for path in (UPLOAD_DIR, REPORT_DIR, RUNS_DIR):
    path.mkdir(parents=True, exist_ok=True)


def _make_run_id() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    return f"run_{timestamp}_{uuid4().hex[:6]}"


def _run_meta_path(run_id: str) -> Path:
    return RUNS_DIR / run_id / "metadata.json"


def _ensure_history_file() -> None:
    if not HISTORY_FILE.exists():
        HISTORY_FILE.write_text("[]", encoding="utf-8")


def create_run_context(
    run_name: str,
    input_filename: str,
    expected_filename: str,
    file_type: str,
    program: str | None = None,
    schema_name: str | None = None,
) -> ValidationRun:
    run_id = _make_run_id()
    (RUNS_DIR / run_id).mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / run_id).mkdir(parents=True, exist_ok=True)
    run = ValidationRun(
        run_id=run_id,
        run_name=run_name.strip() or run_id,
        created_at=datetime.utcnow(),
        input_filename=input_filename,
        expected_filename=expected_filename,
        file_type=file_type,
        program=program or None,
        schema_name=schema_name or None,
    )
    update_run(run)
    return run


def save_upload_file(upload_file: UploadFile, run_id: str, label: str) -> Path:
    suffix = Path(upload_file.filename).suffix
    if not suffix:
        raise ValueError(f"{label.title()} file must include an extension")
    destination = UPLOAD_DIR / run_id / f"{label}{suffix.lower()}"
    content = upload_file.file.read()
    if not content:
        raise ValueError(f"{label.title()} file is empty")
    destination.write_bytes(content)
    return destination


def update_run(run: ValidationRun) -> None:
    _ensure_history_file()
    meta_path = _run_meta_path(run.run_id)
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(run.model_dump_json(indent=2), encoding="utf-8")

    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    history = [item for item in history if item["run_id"] != run.run_id]
    history.insert(0, run.model_dump(mode="json"))
    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")


def load_run(run_id: str) -> ValidationRun | None:
    meta_path = _run_meta_path(run_id)
    if not meta_path.exists():
        return None
    return ValidationRun.model_validate_json(meta_path.read_text(encoding="utf-8"))


def list_runs() -> list[ValidationRun]:
    _ensure_history_file()
    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return [ValidationRun.model_validate(item) for item in history]
