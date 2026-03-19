from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.file_service import load_run

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/runs/{run_id}")
async def get_run(run_id: str):
    run = load_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run.model_dump()


@router.get("/runs/{run_id}/report")
async def get_run_report(run_id: str):
    run = load_run(run_id)
    if run is None or not run.report_csv_path:
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(path=run.report_csv_path, filename=f"{run_id}_discrepancies.csv")
