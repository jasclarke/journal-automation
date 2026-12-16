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
    except Exception:
        logger.error('An error occured', exc_info=True)
        raise

def download_journal_files(sender: str, path: Path) -> None:
    try:
        email_threads = ezgmail.search(f'label:UNREAD has:attachment from:{sender} subject:journal')
        num_email_threads = len(email_threads)
        logger.info(f'Retrieved {num_email_threads} email threads.')

        if num_email_threads > 0:
            for email_thread in email_threads:
                email_thread.messages[len(email_thread.messages) - 1].downloadAllAttachments(downloadFolder=path)
        else:
            logger.error('No email threads were retrieved.')
            raise Exception('No email threads were retrieved.')
    except ezgmail.EZGmailException:
        logger.critical('An error occured trying to download the journal files', exc_info=True)
        raise
    except Exception:
        logger.critical('An error occured', exc_info=True)
        raise

def mark_as_read(sender: str):
    try:
        email_threads = ezgmail.search(f'label:UNREAD has:attachment from:{sender} subject:journal')
        num_email_threads = len(email_threads)
        logger.info(f'Retrieved {num_email_threads} email threads.')
        
        if num_email_threads > 0:
            for email_thread in email_threads:
                email_thread.messages[len(email_thread.messages) - 1].markAsRead()
    except ezgmail.EZGmailException:
            logger.critical('An error occured marking the emails as read', exc_info=True)
            raise
    except Exception:
        logger.critical('An error occured', exc_info=True)
        raise