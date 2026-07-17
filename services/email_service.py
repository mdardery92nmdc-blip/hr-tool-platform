import asyncio, html, logging, re, shutil, zipfile
from pathlib import Path
import pandas as pd
from config import settings
from services.job_service import update_job
logger=logging.getLogger(__name__)
REQUIRED={'Name','Email','Attachment_File_Name'}; EMAIL=re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
class BulkEmailError(ValueError): pass

def mail_config():
    from fastapi_mail import ConnectionConfig
    settings.validate_mail()
    return ConnectionConfig(MAIL_USERNAME=settings.mail_username,MAIL_PASSWORD=settings.mail_password,MAIL_FROM=settings.mail_from,MAIL_FROM_NAME=settings.mail_from_name,MAIL_PORT=settings.mail_port,MAIL_SERVER=settings.mail_server,MAIL_STARTTLS=settings.mail_starttls,MAIL_SSL_TLS=settings.mail_ssl_tls,USE_CREDENTIALS=settings.mail_use_credentials,VALIDATE_CERTS=settings.mail_validate_certs)

def safe_extract_zip(source: Path, destination: Path):
    if not zipfile.is_zipfile(source): raise BulkEmailError('The attachment archive is not a valid ZIP')
    destination.mkdir(parents=True,exist_ok=True); base=destination.resolve()
    with zipfile.ZipFile(source) as archive:
        items=archive.infolist()
        if len(items)>2000: raise BulkEmailError('The attachment ZIP contains too many files')
        if sum(x.file_size for x in items)>250*1024*1024: raise BulkEmailError('The attachment ZIP expands beyond 250 MB')
        for item in items:
            target=(base/item.filename).resolve()
            if base not in target.parents and target!=base: raise BulkEmailError(f'Unsafe ZIP entry: {item.filename}')
            if ((item.external_attr>>16)&0o170000)==0o120000: raise BulkEmailError('ZIP symbolic links are not allowed')
        archive.extractall(base)

def attachment_index(directory: Path):
    result={}
    for path in directory.rglob('*'):
        if path.is_file():
            key=path.name.casefold()
            if key in result: raise BulkEmailError(f'Duplicate attachment filename: {path.name}')
            result[key]=path
    return result

def read_recipients(path: Path):
    try: frame=pd.read_excel(path,engine='openpyxl',dtype=str).fillna('')
    except Exception as exc: raise BulkEmailError('The recipient workbook could not be read') from exc
    frame.columns=[str(x).strip() for x in frame.columns]; missing=REQUIRED.difference(frame.columns)
    if missing: raise BulkEmailError('Excel is missing required columns: '+', '.join(sorted(missing)))
    if frame.empty: raise BulkEmailError('The recipient workbook has no data rows')
    return frame

async def send_bulk_emails(excel: Path, archive: Path | None, subject: str | None, extracted: Path, job_id: str):
    frame=await asyncio.to_thread(read_recipients,excel); attachments={}
    if archive:
        await asyncio.to_thread(safe_extract_zip,archive,extracted); attachments=attachment_index(extracted)
    from fastapi_mail import FastMail, MessageSchema, MessageType
    mailer=FastMail(mail_config()); counts={'sent':0,'failed':0,'skipped':0}; subject=(subject or settings.mail_subject).strip()[:200]
    if not subject: raise BulkEmailError('Email subject cannot be empty')
    for index,row in frame.iterrows():
        row_number=int(index)+2; name=str(row['Name']).strip(); address=str(row['Email']).strip(); filename=Path(str(row['Attachment_File_Name']).strip()).name
        if not name or not EMAIL.fullmatch(address): counts['skipped']+=1; update_job(job_id,**counts,message=f'Processing row {row_number}'); continue
        attached=[]
        if filename:
            match=attachments.get(filename.casefold())
            if not match: counts['failed']+=1; update_job(job_id,**counts,message=f'Attachment missing at row {row_number}'); continue
            attached=[str(match)]
        message=MessageSchema(subject=subject,recipients=[address],body=f'<p>Dear {html.escape(name)},</p><p>Please find your HR communication attached, where applicable.</p><p>Regards,<br>HR Operations</p>',subtype=MessageType.html,attachments=attached)
        try: await mailer.send_message(message); counts['sent']+=1
        except Exception: counts['failed']+=1; logger.exception('Email delivery failed at Excel row %s',row_number)
        update_job(job_id,**counts,message=f'Processing row {row_number}')
        if settings.mail_send_delay_seconds: await asyncio.sleep(settings.mail_send_delay_seconds)
    return counts

async def run_bulk_email_job(job_id: str, excel: Path, archive: Path | None, subject: str | None, job_dir: Path):
    update_job(job_id,status='processing',message='Reading workbook')
    try:
        counts=await send_bulk_emails(excel,archive,subject,job_dir/'attachments',job_id)
        update_job(job_id,status='completed',message='Processing completed',**counts)
    except Exception as exc:
        logger.exception('Bulk email job %s failed',job_id); update_job(job_id,status='failed',message=str(exc))
    finally: shutil.rmtree(job_dir,ignore_errors=True)
