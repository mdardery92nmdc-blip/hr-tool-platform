import re
from pathlib import Path
import pandas as pd, pytesseract
from pdf2image import convert_from_path, pdfinfo_from_path
from PIL import Image, ImageOps
from config import settings
IMAGE_EXTENSIONS={'.png','.jpg','.jpeg','.tif','.tiff','.bmp'}
class OcrProcessingError(ValueError): pass

def prepare(image: Image.Image) -> Image.Image: return ImageOps.autocontrast(ImageOps.grayscale(image))
def fields(text: str) -> dict[str,str]:
    result={}
    for line in text.splitlines():
        match=re.match(r'^\s*([^:]{2,60})\s*:\s*(.+?)\s*$',line)
        if match: result.setdefault(re.sub(r'\s+',' ',match.group(1)).strip(),match.group(2).strip())
    return result

def extract_document(path: Path):
    try:
        if path.suffix.lower()=='.pdf':
            page_count=int(pdfinfo_from_path(str(path)).get('Pages',0))
            if page_count<1: raise OcrProcessingError(f'No pages found in {path.name}')
            if page_count>settings.max_pdf_pages: raise OcrProcessingError(f'{path.name} exceeds the page limit')
            images=convert_from_path(str(path),dpi=settings.ocr_dpi)
        elif path.suffix.lower() in IMAGE_EXTENSIONS:
            with Image.open(path) as image: images=[image.convert('RGB')]
        else: raise OcrProcessingError(f'Unsupported OCR type: {path.suffix}')
    except OcrProcessingError: raise
    except Exception as exc: raise OcrProcessingError(f'Could not render {path.name}') from exc
    if not images: raise OcrProcessingError(f'No pages found in {path.name}')
    if len(images)>settings.max_pdf_pages: raise OcrProcessingError(f'{path.name} exceeds the page limit')
    summary=[]; raw=[]
    for page,image in enumerate(images,1):
        try: text=pytesseract.image_to_string(prepare(image)).strip()
        except pytesseract.TesseractNotFoundError as exc: raise OcrProcessingError('Tesseract OCR is not installed or not on PATH') from exc
        found=fields(text); summary.append({'Source_File':path.name,'Page':page,'Detected_Fields':len(found),**found}); raw.append({'Source_File':path.name,'Page':page,'Raw_Text':text})
    return summary,raw

def process_timesheets(paths: list[Path], output: Path) -> Path:
    summary=[]; raw=[]; errors=[]
    for path in paths:
        try:
            a,b=extract_document(path); summary.extend(a); raw.extend(b)
        except OcrProcessingError as exc: errors.append({'Source_File':path.name,'Error':str(exc)})
    if not summary and errors: raise OcrProcessingError(errors[0]['Error'])
    with pd.ExcelWriter(output,engine='openpyxl') as writer:
        pd.DataFrame(summary).to_excel(writer,sheet_name='Extracted_Data',index=False)
        pd.DataFrame(raw).to_excel(writer,sheet_name='Raw_Text',index=False)
        if errors: pd.DataFrame(errors).to_excel(writer,sheet_name='Errors',index=False)
    return output
