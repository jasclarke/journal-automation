# test_documents.py

import documents
import pytest
import shutil

from pathlib import Path
from pypdf import PdfReader

FIXTURES_DIR = Path(__file__).parent / 'fixtures'
WORD_DIR = FIXTURES_DIR / 'word'
PDF_DIR = FIXTURES_DIR / 'pdf'

@pytest.fixture(params=WORD_DIR.iterdir())
def word_file(request, tmp_path):
    return WORD_DIR / request.param

def test_doc_to_pdf(word_file, tmp_path):
    output_pdf = tmp_path / f'{word_file.stem}.pdf'
    documents.doc_to_pdf(word_file, output_pdf)

    assert output_pdf.exists()

def test_missing_file(tmp_path):
    word_file = FIXTURES_DIR / 'missing file.doc'
    output_pdf = tmp_path / f'{word_file.stem}.pdf'

    with pytest.raises(Exception, match='Internal rendering error.'):
        documents.doc_to_pdf(word_file, output_pdf)
        
def test_merge_pdfs(tmp_path):
    output_pdf = tmp_path / documents.merge_pdfs(PDF_DIR, tmp_path)
    reader = PdfReader(output_pdf)

    assert output_pdf.is_file()
    assert len(reader.pages) == 64

def test_process_docs(tmp_path):
    dir_contents = list(WORD_DIR.iterdir())
    [shutil.copy(file, tmp_path / file.name) for file in dir_contents]
    documents.process_docs(list(tmp_path.iterdir()), tmp_path)

    one_pdf = tmp_path / '1.pdf'
    assert (one_pdf).is_file()
    reader = PdfReader(one_pdf)
    assert len(reader.pages) == 40

    two_pdf = tmp_path / '2.pdf'
    assert (two_pdf).is_file()
    reader = PdfReader(two_pdf)
    assert len(reader.pages) == 24

    three_pdf = tmp_path / '3.pdf'
    assert (three_pdf).is_file()
    reader = PdfReader(three_pdf)
    assert len(reader.pages) == 5

    four_pdf = tmp_path / '4.pdf'
    assert (four_pdf).is_file()
    reader = PdfReader(four_pdf)
    assert len(reader.pages) == 5

    five_pdf = tmp_path / '5.pdf'
    assert (five_pdf).is_file()
    reader = PdfReader(five_pdf)
    assert len(reader.pages) == 4

def test_unplanned_file(tmp_path):
    dir_contents = list(PDF_DIR.iterdir())
    shutil.copy(dir_contents[0], tmp_path / 'IC Journal.pdf')

    with pytest.raises(Exception, match='Unexpected file. Check log for details.'):
        documents.process_docs(list(tmp_path.iterdir()), tmp_path)
