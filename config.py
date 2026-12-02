# config.py

import logging
import os

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

def check_dotenv():
    if load_dotenv():
        logging.debug('.env file found and has values.')
    else:
        logging.critical('.env file not found or has no environment variables are set.')
            
def get_env(keys: list[str]) -> dict[str, str]:
    missing = [key for key in keys if key not in os.environ]

    if len(missing) > 0:
        logger.critical(f'Missing environment variables: {', '.join(missing)}')
        raise Exception('Malformed configuration. Please see log for details.')
    
    env = {key: os.environ[key] for key in keys}
    env['MISSING'] = str(len(missing))
    return env

CONFIG = get_env([
    'HOST', 
    'WPDM_API_KEY', 
    'FTP_USERNAME', 
    'FTP_PASSWORD', 
    'JOURNAL_DOCS_PATH', 
    'PUBLISHED_JOURNALS_PATH',
    'ENVIRONMENT',
    'FTP_DIR',
    'URL',
    'PDF_ICON',
    'KEY_FILE',
    'CERT_FILE',
    'RECIPIENT',
    'RECIPIENT_NAME'
])