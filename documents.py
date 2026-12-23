# documents.py: Document processing functions

import datetime
import logging
import os
import shutil
import subprocess
import sys

from pathlib import Path
from pypdf import PdfWriter

logger = logging.getLogger(__name__)

def merge_pdfs(input_dir: Path, output_dir: Path) -> str:
    merger = PdfWriter()
    doc_name = f'Published_{datetime.datetime.now().strftime('%d_%m_%y')}.pdf'

    try:
        for filename in sorted(Path(input_dir).glob('*.pdf')):
            logger.debug(f'PDF File: {filename}')
            merger.append(filename)

        merger.write(Path(output_dir) / doc_name)
        logger.info(f'Successfully merged PDF documents as {doc_name} in {output_dir}.')
        return doc_name
    except Exception:
        logger.critical('An error occurred merging the document', exc_info=True)
        raise


def doc_to_pdf(file_path: Path, output_dir: Path) -> None:
    libre_office: str

    if sys.platform == 'linux':
        libre_office = '/usr/bin/libreoffice'
    elif sys.platform == 'darwin':
        libre_office = '/Applications/LibreOffice.app/Contents/MacOS/soffice'
    elif sys.platform == 'win32':
        libre_office = 'C:\\Program Files\\LibreOffice\\program\\soffice.exe'
    else:
        logger.critical('Unsupported operating system.')
        raise Exception('Unsupported operating system.')

    command = [
        libre_office,
        '--headless',
        '--convert-to', 'pdf',
        '--outdir', output_dir,
        file_path
    ]

    logger.debug(f'Input file path {file_path}')
    logger.debug(f'Output file path {output_dir}')

    try:
        if os.name == 'posix':
            subprocess.run(command, check=True, timeout=60)
        else:
            subprocess.run(command, check=True, shell=True, timeout=60)
        
        if not (output_dir / f'{file_path.stem}.pdf').is_file():
            raise Exception('Internal rendering error.')
        
        logger.info(f'{file_path.name} was converted to a PDF successfully.')
    except subprocess.TimeoutExpired:
        logger.critical('Conversion timed out. Terminating LibreOffice process.')
        raise Exception('PDF conversion timed out.')
    except subprocess.CalledProcessError:
        logger.critical('Libre Office encountered an internal rendering error.')
        raise Exception('Internal rendering error.')
    except Exception:
        logger.critical('An error occurred', exc_info=True)
        raise

def process_docs(dir_contents: list, doc_path: Path) -> None:
    try:
        for filename in dir_contents:
            logger.info(f'Processing file: {filename}')

            if filename.is_file() and filename.suffix.lower() in {'.doc', '.docx'}:
                doc_to_pdf(filename, doc_path)
                logger.info(f'Converted {filename.stem} to a PDF successfully.')
                pdf_file = doc_path / (str(filename.stem) + '.pdf')
            else:
                logger.info(f'This is not a word file: {filename}')
                pdf_file = filename

            if filename.stem[0:7] == 'Journal':
                shutil.move(pdf_file, doc_path / '1.pdf')
                logger.info(f'Renamed {pdf_file} to {doc_path / '1.pdf'}')
            elif filename.stem[0:2] == 'MD':
                shutil.move(pdf_file, doc_path / '2.pdf')
                logger.info(f'Renamed {pdf_file} to {doc_path / '2.pdf'}')
            elif filename.stem[0:7] == 'JOURNAL':
                shutil.move(pdf_file, doc_path / '3.pdf')
                logger.info(f'Renamed {pdf_file} to {doc_path / '3.pdf'}')
            elif filename.stem[0:2] == 'ID':
                shutil.move(pdf_file, doc_path / '4.pdf')
                logger.info(f'Renamed {pdf_file} to {doc_path / '4.pdf'}')
            elif filename.stem[0:3] == 'NPV':
                shutil.move(pdf_file, doc_path / '5.pdf')
                logger.info(f'Renamed {pdf_file} to {doc_path / '5.pdf'}')
            else:
                logger.error(f'{filename} not accounted for in the renaming process.')
                raise Exception('Unexpected file. Check log for details.')
    except Exception:
        logger.critical('An error occured.', exc_info=True)
        raise