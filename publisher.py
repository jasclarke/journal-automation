# publisher.py: API calls and FTP uploads.
import config
import logging
import requests
import subprocess
import time

from ftplib import FTP_TLS

logger = logging.getLogger(__name__)

def upload_journal_test(merged_document: str, ftp_dir:str, key_file: str, cert_file: str, host: str, username: str, password: str, path: str) -> None:
    command = [
        'python3', 
        '-m', 'pyftpdlib',
        '--tls',
        '--keyfile', key_file,
        '--certfile', cert_file,
        '--tls-control-required',
        '--tls-data-required',
        '-w',
        '-p', '21',
        '-d', ftp_dir,
        '-u', username,
        '-P', password
    ]

    ftp_server = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    logger.info('Test FTP server started')
    
    try:
        time.sleep(1)

        if upload_journal(path, merged_document, host, username, password):
            logger.info(f'{merged_document} was uploaded successfully.')
        else:
            logger.critical(f'{merged_document} failed to upload.')
            raise Exception('The document failed to upload. Check logs for details.')
    finally:
        ftp_server.terminate()
        ftp_server.wait()
        logger.info('Test FTP server stopped.')

def publish_journal(session: requests.Session, url: str, title: str, category: list, status: str, icon: str, files: dict[str, str], author: int, access: list) -> str:
    data = {
        'title': title,
        'status': status,
        'icon': icon,
        'categories': category,
        'files': files,
        'author': author,
        'access': access
    }

    try:
        response = session.post(url + '/packages', json=data)
        logger.debug(response.text)
        response.raise_for_status()

        response_json = response.json()
        logger.debug(response_json)

        return response_json['permalink']
    except requests.exceptions.JSONDecodeError as e:
        logger.critical(f'JSON error: {e}')
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException as e:
        logger.critical(f'Unable to publish journal: {e}')
        raise Exception('Request Error! Please see the logs for details')
    except Exception as e:
        logger.critical(f'Unable to retrieve category: {e}')
        raise Exception('An error occured! Please see the logs for details')


def get_category(session: requests.Session, url: str, parent: int, name: str) -> int | None:
    params = {
        'orderby': 'term_id',
        'order': 'DESC',
        'parent': parent
    }

    try:
        response = session.get(url + '/categories', params=params)
        logger.debug(response.text)
        response.raise_for_status()

        categories = response.json()
        logger.debug(f'Categories found: {categories}')

        for category in categories:
            if category['name'] == name:
                return category['term_id']
            
        return None
    except requests.exceptions.JSONDecodeError as e:
        logger.critical(f'JSON error: {e}')
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException as e:
        logger.critical(f'Unable to retrieve category: {e}')
        raise Exception('Request Error! Please see the logs for details')
    except Exception as e:
        logger.critical(f'Unable to retrieve category: {e}')
        raise Exception('An error occured! Please see the logs for details')

def create_category(session: requests.Session, url: str, name: str, parent: int) -> int:
    data = {
        'name': name,
        'parent': parent
    }

    try:
        response = session.post(url + '/categories', json=data)
        logger.debug(response.text)
        response.raise_for_status()

        response_json = response.json()
        logger.debug(response_json)

        return response_json['term_id']
    except requests.exceptions.JSONDecodeError as e:
        logger.critical(f'JSON error: {e}')
        raise Exception('JSON error! Please see the logs for details')
    except requests.RequestException as e:
        logger.critical(f'Unable to retrieve category: {e}')
        raise Exception('Request Error! Please see the logs for details')
    except Exception as e:
        logger.critical(f'Unable to retrieve category: {e}')
        raise Exception('An error occured! Please see the logs for details')


def upload_journal(path: str, file_name: str, host: str, username: str, password: str) -> None:
    file_path = path + '/' + file_name

    try:
        with FTP_TLS(host, username, password) as ftps:
            ftps.prot_p()

            try:
                with open(file_path, 'rb') as journal:
                    ftps.storbinary(f'STOR {file_name}', journal)
                    logging.info(f'{file_path} was uploaded successfully.')
            except FileNotFoundError:
                logger.critical(f'{file_name} was not found.')
                raise FileNotFoundError
            except Exception as e:
                logger.critical(f'Journal Upload Error: {e}')
                raise Exception({e})
    except Exception as e:
        logger.critical(f'FTP Connection error {e}')
        raise Exception({e})