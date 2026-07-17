import asyncio
from pathlib import Path
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from services.file_service import UploadValidationError,cleanup_directory,create_job_directory,safe_filename,save_upload,validate_extension,validate_signature
from services.pdf_service import PdfProcessingError,split_pdf_to_zip,unlock_pdf
router=APIRouter(prefix='/api/pdf',tags=['PDF Toolkit'])

async def store_pdf(upload: UploadFile, job_dir: Path) -> Path:
    validate_extension(upload.filename,{'.pdf'})
    source=job_dir/safe_filename(upload.filename,'document.pdf')
    await save_upload(upload,source); validate_signature(source,'pdf'); return source

@router.post('/unlock',response_class=FileResponse)
async def unlock_endpoint(file: UploadFile=File(...), password: str=Form('')):
    job=create_job_directory('pdf-unlock')
    try:
        source=await store_pdf(file,job); target=job/f'unlocked_{source.name}'
        await asyncio.to_thread(unlock_pdf,source,target,password)
        return FileResponse(target,media_type='application/pdf',filename=target.name,background=BackgroundTask(cleanup_directory,job))
    except (UploadValidationError,PdfProcessingError) as exc:
        cleanup_directory(job); raise HTTPException(400,str(exc)) from exc
    except Exception as exc:
        cleanup_directory(job); raise HTTPException(500,'PDF unlock failed') from exc

@router.post('/split',response_class=FileResponse)
async def split_endpoint(file: UploadFile=File(...)):
    job=create_job_directory('pdf-split')
    try:
        source=await store_pdf(file,job); target=await asyncio.to_thread(split_pdf_to_zip,source,job/'pages')
        return FileResponse(target,media_type='application/zip',filename=f'{source.stem}_pages.zip',background=BackgroundTask(cleanup_directory,job))
    except (UploadValidationError,PdfProcessingError) as exc:
        cleanup_directory(job); raise HTTPException(400,str(exc)) from exc
    except Exception as exc:
        cleanup_directory(job); raise HTTPException(500,'PDF split failed') from exc
