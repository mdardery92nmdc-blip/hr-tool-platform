# Senior Engineering Review

## Reviewed files and fixes

- `main.py`: every router registered, absolute static path, logging, health check, stale-file cleanup.
- `config.py`: validated environment parsing and no embedded secrets.
- `routers/views.py`: all UI routes are active.
- `routers/pdf_tools.py`: bounded streaming uploads, signature validation, thread offloading, safe response cleanup.
- `routers/timesheet.py`: file-count/type/size validation, thread offloading, safe cleanup.
- `routers/mailer.py`: stages uploads before BackgroundTasks, returns HTTP 202 and exposes job status.
- `services/file_service.py`: centralized safe filenames, limits, signatures, and cleanup.
- `services/pdf_service.py`: password support, page limits, encrypted/damaged PDF handling, deterministic names, and migration to the maintained `pypdf` package.
- `services/ocr_service.py`: PDF/image OCR, page-count preflight, preprocessing, structured/raw/error worksheets.
- `services/email_service.py`: `.env` SMTP, schema checks, HTML escaping, ZIP traversal/symlink/bomb defenses, case-insensitive attachment matching, row-level continuation.
- `services/job_service.py`: thread-safe bounded in-memory status.
- Templates: accessible multipart forms and working navigation.
- Tests: route smoke tests, rejected file regression, PDF splitting, ZIP traversal.

## Remaining production decision

Authentication cannot be safely invented without the organization's identity provider details. Add SSO and role authorization before exposing HR files. Replace in-process background jobs with a durable queue for business-critical mailing.
