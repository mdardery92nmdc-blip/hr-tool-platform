import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from config import BASE_DIR,settings
from routers.mailer import router as mailer_router
from routers.pdf_tools import router as pdf_router
from routers.timesheet import router as timesheet_router
from routers.views import router as views_router
from services.file_service import cleanup_stale_directories
logging.basicConfig(level=getattr(logging,settings.log_level,logging.INFO),format='%(asctime)s %(levelname)s %(name)s: %(message)s')
@asynccontextmanager
async def lifespan(_: FastAPI):
    cleanup_stale_directories(settings.temp_dir); yield
app=FastAPI(title='HR Operations Platform',version='1.0.0',lifespan=lifespan)
app.mount('/static',StaticFiles(directory=str(BASE_DIR/'static')),name='static')
app.include_router(views_router); app.include_router(pdf_router); app.include_router(timesheet_router); app.include_router(mailer_router)
@app.get('/health',tags=['System'])
async def health(): return {'status':'ok'}
