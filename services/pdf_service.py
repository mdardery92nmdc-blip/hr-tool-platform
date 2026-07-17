import zipfile
from pathlib import Path
import pikepdf
from pypdf import PdfReader, PdfWriter
from config import settings

class PdfProcessingError(ValueError): pass

def unlock_pdf(input_pdf: Path, output_pdf: Path, password: str='') -> Path:
    try:
        with pikepdf.open(input_pdf, password=password) as document:
            if len(document.pages)>settings.max_pdf_pages: raise PdfProcessingError('PDF exceeds the configured page limit')
            document.save(output_pdf)
    except pikepdf.PasswordError as exc: raise PdfProcessingError('The PDF password is incorrect or required') from exc
    except pikepdf.PdfError as exc: raise PdfProcessingError('The uploaded PDF is damaged or unsupported') from exc
    return output_pdf

def split_pdf_to_zip(input_pdf: Path, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        reader=PdfReader(str(input_pdf), strict=False)
        if reader.is_encrypted: raise PdfProcessingError('Unlock the PDF before splitting it')
        count=len(reader.pages)
        if count==0: raise PdfProcessingError('The PDF has no pages')
        if count>settings.max_pdf_pages: raise PdfProcessingError('PDF exceeds the configured page limit')
        pages=[]; width=max(4,len(str(count)))
        for index,page in enumerate(reader.pages,1):
            writer=PdfWriter(); writer.add_page(page)
            target=output_dir/f'page_{index:0{width}d}.pdf'
            with target.open('wb') as stream: writer.write(stream)
            pages.append(target)
    except PdfProcessingError: raise
    except Exception as exc: raise PdfProcessingError('The uploaded PDF is damaged or unsupported') from exc
    archive_path=output_dir/'split_pages.zip'
    with zipfile.ZipFile(archive_path,'w',zipfile.ZIP_DEFLATED) as archive:
        for page in pages: archive.write(page,page.name)
    return archive_path
