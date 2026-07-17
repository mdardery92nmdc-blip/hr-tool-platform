from fastapi.testclient import TestClient
from main import app
client=TestClient(app)
def test_health(): assert client.get('/health').json()=={'status':'ok'}
def test_pages():
    for path in ['/','/timesheet-ocr','/pdf-toolkit','/bulk-mailer']: assert client.get(path).status_code==200
def test_reject_csv(): assert client.post('/api/mailer/send',files={'excel_file':('x.csv',b'a,b','text/csv')}).status_code==400
