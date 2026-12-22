# Journal publication automation: automate_journal.py
# This automates the process of retrieving, processing and uploading the journal.

import config
import documents
import datetime
import logging
import mailer
import os
import publisher
import requests
import shutil
import sys

from pathlib import Path

logger = logging.getLogger(__name__)

def configure_logging():
    config.LOG_DIR.mkdir(exist_ok=True)

    logging.basicConfig(
        filename=config.LOG_DIR / config.LOG_FILE,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(name)s: %(message)s'
    )

def main() -> None:
    configure_logging()
    settings = config.load_settings()
    
    try:
        # Setup logging and download files.
        mailer.download_journal_files(settings.email.recipient, settings.paths.docs_path)

        # Check for files in the directory
        logging.info('Checking for files in the directory.')
        dir_contents = list(settings.paths.docs_path.iterdir())
            
        if len(dir_contents) == 0:
            logger.error(f'No files in the directory: {settings.paths.docs_path}')
            raise FileNotFoundError('No files were found. Check log for details')

        logger.info('Files found. Commencing word file conversion process.')
        
        # Convert MS Word files to PDF and assign names for merging order.
        documents.process_docs(dir_contents, settings.paths.docs_path)

        # Merging documents and delete downloaded files post processing.
        merged_document = documents.merge_pdfs(settings.paths.docs_path, settings.paths.merged_doc_path)

        # Upload Journal to WPDM directory.
        logger.info('Attempting to upload journal to WPDM directory')

        if settings.environment == 'PROD':
            publisher.upload_journal(settings.paths.merged_doc_path, merged_document, settings.ftp)
        elif settings.environment == 'TEST':
            publisher.upload_journal_test(merged_document, settings.paths.merged_doc_path, settings.ftp)

        # Session for WPDM API calls.
        session = requests.Session()
        session.headers.update({
            'Authorization': f'Bearer {settings.wpdm.api_key}',
            'Content-type': 'application/json'
        })

        # Retrieve or Create WPDM categories.
        logger.info('Commencing WPDM category check/create process.')
        now = datetime.datetime.now()
        year_category = publisher.get_category(session, settings.wpdm.api_url, 0, str(now.year)) or publisher.create_category(session, settings.wpdm.api_url, now.strftime('%Y'), 0)
        month_category = publisher.get_category(session, settings.wpdm.api_url, year_category, str(now.strftime('%m - %B'))) or publisher.create_category(session, settings.wpdm.api_url, now.strftime('%m - %B'), year_category)

        # Publish Journal
        journal_title = 'Journal Published ' + now.strftime('%d-%m-%y')
        logger.info('Attempting to publish journal.')
        journal_url = publisher.publish_journal(session, settings.wpdm, journal_title, [month_category], 'publish', {'1': merged_document}, 13, ['guest'])
        logger.info(f'The journal was published at {journal_url}.')

        # Clean up downloaded files and processed emails.
        logger.info('Commencing cleanup process')
                        
        for filename in Path(settings.paths.docs_path).iterdir():
            os.unlink(filename)
            logger.info(f'deleted {filename}')

        mailer.mark_as_read(settings.email.recipient)
        logger.info('Email(s) marked as read.')
    except Exception as e:
        logger.exception('An error occurred.')
        print(f'An error occurred: {e}')
        sys.exit(1)
    finally:
        try:
            mailer.email_log(settings.email.recipient, settings.email.recipient_name)
            logger.info('The log was emailed successfully.')
        except Exception as e:
            logger.exception('An error occurred emailing the log.')
            print(f'An error occurred: {e}')
            
if __name__ == '__main__':
    main()