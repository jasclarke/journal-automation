# test_documents.py

import documents
import pytest
import shutil

from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / 'fixtures'

@pytest.fixture(params=FIXTURES_DIR.iterdir())
def word_file(request, tmp_path):
    return FIXTURES_DIR / request.param

def test_doc_to_pdf(word_file, tmp_path):
    output_pdf = tmp_path / f'{word_file.stem}.pdf'
    documents.doc_to_pdf(word_file, output_pdf)

    assert output_pdf.exists()

def test_missing_file(tmp_path):
    word_file = FIXTURES_DIR / 'missing file.doc'
    output_pdf = tmp_path / f'{word_file.stem}.pdf'

    with pytest.raises(Exception, match='Internal rendering error.') as exc_info:
        documents.doc_to_pdf(word_file, output_pdf)