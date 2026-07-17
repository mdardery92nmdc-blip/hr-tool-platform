import zipfile
from pypdf import PdfReader,PdfWriter
from services.pdf_service import split_pdf_to_zip
def test_split(tmp_path):
    source=tmp_path/'a.pdf'; writer=PdfWriter(); writer.add_blank_page(width=100,height=100); writer.add_blank_page(width=100,height=100)
    with source.open('wb') as stream: writer.write(stream)
    archive=split_pdf_to_zip(source,tmp_path/'pages')
    with zipfile.ZipFile(archive) as value: assert sorted(value.namelist())==['page_0001.pdf','page_0002.pdf']
