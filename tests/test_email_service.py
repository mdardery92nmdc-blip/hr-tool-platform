import zipfile,pytest
from services.email_service import BulkEmailError,safe_extract_zip
def test_traversal(tmp_path):
    source=tmp_path/'bad.zip'
    with zipfile.ZipFile(source,'w') as archive: archive.writestr('../outside.txt','blocked')
    with pytest.raises(BulkEmailError): safe_extract_zip(source,tmp_path/'extract')
