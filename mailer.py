# mailer.py: download attachments and send email logs.

import config
import datetime
import ezgmail
import logging

from pathlib import Path

logger = logging.getLogger(__name__)

def email_log(to: str, name: str) -> None:
    subject = 'journal upload log ' + datetime.datetime.now().strftime('%d-%m-%Y')
    log_file = config.LOG_DIR / config.LOG_FILE
    body = f'Hi {name},\n\n Please see the following for the logs:\n\n'

    try:
        with open(log_file, 'r') as log:
            body += log.read()

        ezgmail.send(to, subject, body)
    except FileNotFoundError:
        logger.error(f'Log file {log_file} could not be found.')
        raise FileNotFoundError
    except Exception as e:
        logger.error(f'An error occured: {e}')
        raise Exception({e})

def download_journal_files(sender: str, path: Path) -> None:
    try:
        email_threads = ezgmail.search(f'label:UNREAD has:attachment from:{sender} subject:journal')
        logger.info(f'Retrieved {len(email_threads)} email threads.')

        if len(email_threads) > 0:
            for email_thread in email_threads:
                email_thread.messages[0].downloadAllAttachments(downloadFolder=path)
                email_thread.messages[0].markAsRead()
    except ezgmail.EZGmailException as e:
        logger.critical(f'An error occured trying to download the journal files: {e}')
        raise Exception({e})
    except Exception as e:
        logger.critical(f'An error occured: {e}')
        raise Exception({e})