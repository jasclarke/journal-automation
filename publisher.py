# publisher.py: API calls and FTP uploads.

import logging
import requests
import subprocess
import time

from config import FtpConfig, WpdmConfig, TIMEOUT
from ftplib import FTP_TLS
from pathlib import Path

logger = logging.getLogger(__name__)

def get_category(session: requests.Session, url: str, parent: int, name: str) -> int | None:
    params = {
        'orderby': 'term_id',
        'order': 'DESC',
        'parent': parent
    }

    try:
        response = session.get(url + '/categories', params=params, timeout=TIMEOUT)
        logger.debug(response.text)
        response.raise_for_status()

        categories = response.json()
        logger.debug(f'Categories found: {categories}')

        for category in categories:
            if category['name'] == name:
                return category['term_id']
            
        return None
    except requests.exceptions.JSONDecodeError:
        logger.critical(f'JSON error', exc_info=True)
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException:
        logger.critical(f'Unable to retrieve category', exc_info=True)
        raise requests.RequestException('Request Error! Please see the logs for details')
    except Exception:
        logger.critical(f'Unable to retrieve category', exc_info=True)
        raise Exception('An error occured! Please see the logs for details')

def create_category(session: requests.Session, url: str, name: str, parent: int) -> int:
    data = {
        'name': name,
        'parent': parent
    }

    try:
        response = session.post(url + '/categories', json=data, timeout=TIMEOUT)
        logger.debug(response.text)
        response.raise_for_status()

        response_json = response.json()
        logger.debug(response_json)

        return response_json['term_id']
    except requests.exceptions.JSONDecodeError:
        logger.critical('JSON error', exc_info=True)
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException:
        logger.critical('Unable to retrieve category', exc_info=True)
        raise requests.RequestException('Request Error! Please see the logs for details')
    except Exception:
        logger.critical('Unable to retrieve category', exc_info=True)
        raise Exception('An error occured! Please see the logs for details')


def publish_journal(session: requests.Session, config: WpdmConfig, title: str, category: list, status: str, files: dict[str, str], author: int, access: list) -> str:
    data = {
        'title': title,
        'status': status,
        'icon': config.package_icon,
        'categories': category,
        'files': files,
        'author': author,
        'access': access
    }

    try:
        response = session.post(config.api_url + '/packages', json=data, timeout=TIMEOUT)
        logger.debug(response.text)
        response.raise_for_status()

        response_json = response.json()
        logger.debug(response_json)

        return response_json['permalink']
    except requests.exceptions.JSONDecodeError:
        logger.critical('JSON error', exc_info=True)
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException:
        logger.critical('Unable to publish journal', exc_info=True)
        raise requests.RequestException('Request Error! Please see the logs for details')
    except Exception:
        logger.critical('Unable to retrieve category', exc_info=True)
        raise Exception('An error occured! Please see the logs for details')


def upload_journal(path: Path, file_name: str, config: FtpConfig) -> None:
    file_path = path / file_name

    try:
        with FTP_TLS(config.host, config.username, config.password) as ftps:
            ftps.prot_p()

            try:
                with open(file_path, 'rb') as journal:
                    ftps.storbinary(f'STOR {file_name}', journal)
                    logging.info(f'{file_path.name} was uploaded successfully.')
            except FileNotFoundError:
                logger.critical(f'{file_name} was not found.')
                raise FileNotFoundError
            except Exception:
                logger.critical('Journal Upload Error', exc_info=True)
                raise
    except Exception:
        logger.critical('FTP Connection error.', exc_info=True)
        raise

def upload_journal_test(merged_document: str, path: Path, config: FtpConfig) -> None:
    command = [
        'python3', 
        '-m', 'pyftpdlib',
        '--tls',
        '--keyfile', config.key_file,
        '--certfile', config.cert_file,
        '--tls-control-required',
        '--tls-data-required',
        '-w',
        '-p', '21',
        '-d', config.dir,
        '-u', config.username,
        '-P', config.password
    ]

    server = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    logger.info('Test FTP server started')
    
    try:
        time.sleep(1)
        upload_journal(path, merged_document, config)
    except Exception:
        logger.critical(f'{merged_document} failed to upload', exc_info=True)
        raise
    finally:
        server.terminate()
        server.wait()
        logger.info('Test FTP server stopped.')