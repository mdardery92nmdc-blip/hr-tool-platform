import shutil, time, uuid
from pathlib import Path
from typing import Iterable
from fastapi import UploadFile
from config import settings

class UploadValidationError(ValueError): pass

def create_job_directory(prefix: str) -> Path:
    prefix=''.join(c for c in prefix.lower() if c.isalnum() or c in '-_')
    path=settings.temp_dir/f'{prefix}_{uuid.uuid4().hex}'
    path.mkdir(parents=True, exist_ok=False); return path

def cleanup_directory(path: Path) -> None: shutil.rmtree(path, ignore_errors=True)

def cleanup_stale_directories(root: Path, max_age_hours: int=24) -> None:
    cutoff=time.time()-max_age_hours*3600
    if not root.exists(): return
    for item in root.iterdir():
        try:
            if item.is_dir() and item.stat().st_mtime < cutoff: cleanup_directory(item)
        except OSError: continue

def safe_filename(filename: str | None, fallback: str='upload.bin') -> str:
    value=Path(filename or fallback).name.replace('\x00','').strip()
    return value or fallback

def validate_extension(filename: str | None, allowed: Iterable[str]) -> str:
    suffix=Path(filename or '').suffix.lower(); allowed={x.lower() for x in allowed}
    if suffix not in allowed: raise UploadValidationError('Unsupported file type. Allowed: '+', '.join(sorted(allowed)))
    return suffix

async def save_upload(upload: UploadFile, destination: Path, max_bytes: int | None=None) -> Path:
    limit=max_bytes or settings.max_upload_bytes; total=0
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with destination.open('wb') as output:
            while chunk := await upload.read(1024*1024):
                total += len(chunk)
                if total > limit: raise UploadValidationError(f'{safe_filename(upload.filename)} exceeds the upload limit')
                output.write(chunk)
        if not total: raise UploadValidationError('Uploaded file is empty')
        return destination
    except Exception:
        destination.unlink(missing_ok=True); raise
    finally: await upload.close()

def validate_signature(path: Path, kind: str) -> None:
    header=path.read_bytes()[:8]
    if kind=='pdf' and not header.startswith(b'%PDF-'): raise UploadValidationError('The uploaded file is not a valid PDF')
    if kind in {'zip','xlsx'} and not header.startswith((b'PK\x03\x04',b'PK\x05\x06')): raise UploadValidationError(f'The uploaded file is not a valid {kind.upper()} file')
