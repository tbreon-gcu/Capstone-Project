from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.services.compare_service import compare_dataframes
from app.services.file_service import (
    DATA_DIR,
    create_run_context,
    list_runs,
    load_run,
    save_upload_file,
    update_run,
)
from app.services.parser_service import parse_file
from app.services.report_service import create_reports
from app.services.rule_service import list_programs
from app.services.transform_service import transform_dataframe

router = APIRouter()
BASE_DIR = Path(__file__).resolve().parent.parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/runs/new")
async def new_run_page(request: Request):
    schema_dir = DATA_DIR.parent / "config" / "schemas"
    schemas = sorted(p.stem for p in schema_dir.glob("*.json"))
    programs = list_programs()
    return templates.TemplateResponse(
        "new_run.html",
        {"request": request, "schemas": schemas, "programs": programs, "error": None},
    )


@router.post("/runs")
async def create_run(
    request: Request,
    run_name: str = Form(...),
    input_file: UploadFile = File(...),
    expected_file: UploadFile = File(...),
    file_type: str = Form(...),
    program: Optional[str] = Form(None),
    schema_name: Optional[str] = Form(None),
):
    schema_dir = DATA_DIR.parent / "config" / "schemas"
    schemas = sorted(p.stem for p in schema_dir.glob("*.json"))
    programs = list_programs()
    if file_type not in {"csv", "fixed-width"}:
        return templates.TemplateResponse(
            "new_run.html",
            {
                "request": request,
                "schemas": schemas,
                "programs": programs,
                "error": "Unsupported file type selected.",
            },
            status_code=400,
        )
    if not input_file.filename or not expected_file.filename:
        return templates.TemplateResponse(
            "new_run.html",
            {
                "request": request,
                "schemas": schemas,
                "programs": programs,
                "error": "Both input and expected files are required.",
            },
            status_code=400,
        )

    run = create_run_context(
        run_name=run_name,
        input_filename=input_file.filename,
        expected_filename=expected_file.filename,
        file_type=file_type,
        program=program,
        schema_name=schema_name,
    )

    try:
        input_path = save_upload_file(input_file, run.run_id, "input")
        expected_path = save_upload_file(expected_file, run.run_id, "expected")

        actual_df = parse_file(input_path, file_type=file_type, schema_name=schema_name)
        expected_df = parse_file(expected_path, file_type=file_type, schema_name=schema_name)

        actual_df = transform_dataframe(actual_df)
        expected_df = transform_dataframe(expected_df)

        comparison = compare_dataframes(actual_df, expected_df, program=program)
        summary = create_reports(
            run=run,
            comparison_result=comparison,
            rows_processed=max(len(actual_df), len(expected_df)),
        )
        update_run(summary)
    except Exception as exc:
        run.status = "failed"
        run.error_message = str(exc)
        run.completed_at = datetime.utcnow()
        update_run(run)
        return templates.TemplateResponse(
            "new_run.html",
            {
                "request": request,
                "schemas": schemas,
                "programs": programs,
                "error": f"Run failed: {exc}",
            },
            status_code=400,
        )

    return RedirectResponse(url=f"/runs/{run.run_id}", status_code=303)


@router.get("/runs/{run_id}")
async def run_result(request: Request, run_id: str):
    run = load_run(run_id)
    if run is None:
        return templates.TemplateResponse(
            "error.html",
            {"request": request, "message": f"Run '{run_id}' was not found.", "details": ""},
            status_code=404,
        )
    return templates.TemplateResponse("run_result.html", {"request": request, "run": run})


@router.get("/runs")
async def run_history(request: Request):
    runs = list_runs()
    return templates.TemplateResponse("run_history.html", {"request": request, "runs": runs})
