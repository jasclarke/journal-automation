# test_documents.py

from documents import doc_to_pdf
import pytest
import shutil

from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / 'fixtures'

@pytest.fixture(params=FIXTURES_DIR.iterdir())
def word_file(request, tmp_path):
    src = FIXTURES_DIR / request.param
    dst = tmp_path / request.param
    shutil.copy(src, dst)
    return dst

def test_doc_to_pdf(word_file, tmp_path):
    output_pdf = tmp_path / f'{word_file.stem}.pdf'
    doc_to_pdf(word_file, output_pdf)

    assert output_pdf.exists()