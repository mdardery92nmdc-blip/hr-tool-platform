# Deploy HR Tool Platform on Render

This deployment overlay is designed for the reviewed `hr_fastapi_platform` project.

## Merge the files

Extract this ZIP and copy its three deployment files into the root of the existing project, beside `main.py` and `requirements.txt`:

- `Dockerfile`
- `.dockerignore`
- `render.yaml`
- `config.py` (Render-safe temporary directory configuration)

The final repository must have `render.yaml`, `Dockerfile`, `main.py`, and `requirements.txt` at the same level.

## Push to GitHub

```bash
git init
git add .
git commit -m "Prepare HR Tool Platform for Render"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Never commit `.env`.

## Create the Render service

1. Open the Render Dashboard.
2. Choose **New**, then **Blueprint**.
3. Connect the GitHub repository.
4. Render reads `render.yaml` and builds the Docker image.
5. Enter all environment variables marked `sync: false`.

Required SMTP secrets:

- `MAIL_USERNAME`
- `MAIL_PASSWORD`
- `MAIL_FROM`
- `MAIL_SERVER`

For Microsoft 365 SMTP, use the SMTP settings permitted by your organization's tenant. SMTP AUTH may be disabled by policy. Do not weaken certificate validation to work around SMTP errors.

## Validation

After deployment, open `/health`. It must return:

```json
{"status":"ok"}
```

Then verify the Dashboard and test each tool with non-sensitive sample files. Test the mailer using a small internal recipient list before any real HR batch.

## Operational limitations

- Render's local filesystem is ephemeral. This application intentionally uses `/tmp` only for short-lived processing files.
- FastAPI BackgroundTasks are not durable. A deploy, restart, crash, or scale event can interrupt email processing.
- The in-memory mail job status does not survive restarts and is not shared across instances.
- Keep this service at one instance until mail jobs and status move to Redis/database-backed infrastructure.
- Add authentication and authorization before processing real employee documents on a public URL.
