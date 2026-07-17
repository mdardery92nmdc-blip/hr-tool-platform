import asyncio
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from config import settings
from services.file_service import UploadValidationError,cleanup_directory,create_job_directory,safe_filename,save_upload,validate_extension,validate_signature
from services.ocr_service import IMAGE_EXTENSIONS,OcrProcessingError,process_timesheets
router=APIRouter(prefix='/api/timesheet',tags=['Timesheet OCR']); ALLOWED=IMAGE_EXTENSIONS|{'.pdf'}

@router.post('/process',response_class=FileResponse)
async def process_endpoint(files: list[UploadFile]=File(...)):
    if not files or len(files)>settings.max_ocr_files: raise HTTPException(400,f'Upload between 1 and {settings.max_ocr_files} files')
    job=create_job_directory('timesheet-ocr'); stored=[]
    try:
        for index,upload in enumerate(files,1):
            suffix=validate_extension(upload.filename,ALLOWED); name=safe_filename(upload.filename,f'timesheet_{index}{suffix}')
            target=job/f'{index:03d}_{name}'; await save_upload(upload,target)
            if suffix=='.pdf': validate_signature(target,'pdf')
            stored.append(target)
        output=job/'timesheet_ocr_results.xlsx'; await asyncio.to_thread(process_timesheets,stored,output)
        return FileResponse(output,media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',filename=output.name,background=BackgroundTask(cleanup_directory,job))
    except (UploadValidationError,OcrProcessingError) as exc:
        cleanup_directory(job); raise HTTPException(400,str(exc)) from exc
    except Exception as exc:
        cleanup_directory(job); raise HTTPException(500,'Timesheet OCR failed') from exc
