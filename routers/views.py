from fastapi import APIRouter,Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from config import BASE_DIR
templates=Jinja2Templates(directory=str(BASE_DIR/'templates')); router=APIRouter(tags=['Pages'])
def render(request,template): return templates.TemplateResponse(request=request,name=template,context={})
@router.get('/',response_class=HTMLResponse)
async def dashboard(request: Request): return render(request,'dashboard.html')
@router.get('/timesheet-ocr',response_class=HTMLResponse)
async def timesheet(request: Request): return render(request,'timesheet_ocr.html')
@router.get('/pdf-toolkit',response_class=HTMLResponse)
async def pdf(request: Request): return render(request,'pdf_toolkit.html')
@router.get('/bulk-mailer',response_class=HTMLResponse)
async def mailer(request: Request): return render(request,'bulk_mailer.html')
