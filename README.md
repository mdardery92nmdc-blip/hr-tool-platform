# HR Tool Platform

FastAPI/Jinja2 application with Timesheet OCR, PDF unlock/separation, and a smart bulk mailer.

## Install

Python 3.10+ is required. Timesheet OCR also requires the operating-system packages Tesseract OCR and Poppler.

```bash
python -m venv .venv
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, enter SMTP settings, then run:

```bash
python -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`.

## Bulk mail workbook

Use an `.xlsx` workbook with exact columns `Name`, `Email`, and `Attachment_File_Name`. The attachment value may be blank. If used, it must match one unique filename inside the optional ZIP. The endpoint returns HTTP 202 and an in-process job ID. Check `/api/mailer/status/{job_id}`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Production boundary

Add organization SSO and authorization before deployment. FastAPI BackgroundTasks and the included job registry are process-local and non-durable. Move critical email delivery to a durable queue and database. Use HTTPS, least-privilege SMTP credentials, rate limits, backups, and centralized logs.
