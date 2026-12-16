# documents.py: Document processing functions

import datetime
import logging
import os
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
            subprocess.run(command, check=True, shell=True, timeout=30)
        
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