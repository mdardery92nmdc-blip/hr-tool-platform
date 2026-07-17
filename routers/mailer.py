import uuid
from pathlib import Path
from fastapi import APIRouter,BackgroundTasks,File,Form,HTTPException,UploadFile
from fastapi.responses import HTMLResponse,JSONResponse
from services.email_service import run_bulk_email_job
from services.file_service import UploadValidationError,cleanup_directory,create_job_directory,save_upload,validate_extension,validate_signature
from services.job_service import create_job,get_job
router=APIRouter(prefix='/api/mailer',tags=['Bulk Mailer'])

@router.post('/send')
async def send(background_tasks: BackgroundTasks,excel_file: UploadFile=File(...),attachments_zip: UploadFile | None=File(None),subject: str | None=Form(None),response_format: str=Form('html')):
    job_dir=create_job_directory('bulk-mailer')
    try:
        validate_extension(excel_file.filename,{'.xlsx'}); excel=job_dir/'recipients.xlsx'; await save_upload(excel_file,excel); validate_signature(excel,'xlsx')
        archive=None
        if attachments_zip and attachments_zip.filename:
            validate_extension(attachments_zip.filename,{'.zip'}); archive=job_dir/'attachments.zip'; await save_upload(attachments_zip,archive,100*1024*1024); validate_signature(archive,'zip')
        elif attachments_zip: await attachments_zip.close()
        job_id=uuid.uuid4().hex; create_job(job_id); background_tasks.add_task(run_bulk_email_job,job_id,excel,archive,subject,job_dir)
    except UploadValidationError as exc:
        cleanup_directory(job_dir); raise HTTPException(400,str(exc)) from exc
    except Exception as exc:
        cleanup_directory(job_dir); raise HTTPException(500,'Could not start bulk email processing') from exc
    payload={'status':'accepted','job_id':job_id,'status_url':f'/api/mailer/status/{job_id}','message':'Processing started'}
    if response_format.lower()=='json': return JSONResponse(payload,status_code=202)
    body='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bulk Mailer Job</title><link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet"></head><body class="bg-light"><main class="container py-5"><div class="alert alert-info"><h1 class="h4">Processing started</h1><p>Job ID: <code>'+job_id+'</code></p><p><a href="/api/mailer/status/'+job_id+'">View job status</a></p><a class="btn btn-primary" href="/bulk-mailer">Return to Bulk Mailer</a></div></main></body></html>'
    return HTMLResponse(body,status_code=202)

@router.get('/status/{job_id}')
async def status(job_id: str):
    value=get_job(job_id)
    if not value: raise HTTPException(404,'Job not found')
    return value
