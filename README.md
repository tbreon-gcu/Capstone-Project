# Validation Workbench (Local MVP)

A local FastAPI application that simulates the capstone workflow for validating parsed and transformed files against expected outputs.

## What it does

- Upload source and expected files
- Parse CSV or fixed-width data
- Transform data (trim, normalize column names, numeric conversion)
- Compare actual vs expected values
- Show mismatch results in UI
- Export discrepancy CSV and summary JSON
- Keep local run history

## Stack

- Python 3.11+
- FastAPI + Jinja2 templates
- Pydantic
- pandas
- uvicorn
- pytest

## Project layout

- `app/` application code (routes, services, templates, static files)
- `config/schemas/` fixed-width parsing schemas
- `data/uploads/` uploaded files per run
- `data/reports/` generated reports per run
- `data/runs/` local run metadata and history
- `sample_data/` ready-to-use sample files
- `tests/` parser and comparison tests

## Local setup

### macOS/Linux

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Run tests

```bash
pytest -q
```

## Sample workflow

1. Open the home page.
2. Click **Create New Validation Run**.
3. Upload `sample_data/input_sample.csv` and `sample_data/expected_sample.csv`.
4. Choose `CSV` and run validation.
5. Review summary + discrepancy table.
6. Download the discrepancy CSV from the results page.
7. Open **Run History** to review past runs.

For fixed-width parsing, use:
- `sample_data/input_sample_fixed_width.txt`
- `sample_data/expected_sample_fixed_width.txt`
- schema `sample_fixed_width_schema`

## API endpoints

- `GET /api/health`
- `GET /api/runs/{run_id}`
- `GET /api/runs/{run_id}/report`

## Notebook-based rule authoring

You can build program-specific regex rules in a Jupyter notebook and export them into the app.

Template:
- `notebooks/rule_authoring_template.ipynb`

How to use:
1. Open the notebook in Jupyter.
2. Edit `program` and `rules`.
3. Run all cells to validate and export.
4. The notebook writes `config/rules/<program>.json`.
5. In the app's **New Validation Run** form, select that program in **Program Rule Set**.

Notes:
- The app does not ship hardcoded regex rule sets; rule files must be exported from notebooks into `config/rules/`.
- The app reads exported JSON rule files at runtime; notebooks are the authoring source.
- Each rule must include `column` and `pattern`; `message` is optional.

## Future enhancements (AWS Glue alignment)

- S3 intake for input/expected files
- AWS Glue ETL job integration
- Step Functions orchestration
- Persistent metadata store (RDS/DynamoDB)
- Configurable validation rules engine
- Authentication and role-based access
- Batch and large-scale workload handling
