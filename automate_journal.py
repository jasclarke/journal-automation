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

def configure_logging():
    logging.basicConfig(
        filename=config.LOG_DIR / config.LOG_FILE,
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(name)s: %(message)s'
    )

def main() -> None:
    # Configure logging file and parameters
    configure_logging()

    settings: config.Settings

    try:
        settings = config.load_settings()
    except Exception as e:
        print(f'An error occurred: {e}')

    try:
        files_downloaded = download_journal_files(settings.recipient, config.CONFIG['JOURNAL_DOCS_PATH'])

        if not files_downloaded:
            logging.critical('Files failed to download. Check token or connection')
            raise Exception('Can\'t retrieve the files.')
    except Exception as e:
        print(f'An error occured: {e}')
    
    dir_contents = list(Path(config.CONFIG['JOURNAL_DOCS_PATH']).iterdir())
    
    if len(dir_contents) == 0:
        logging.error(f'No files in the directory: {config.CONFIG['JOURNAL_DOCS_PATH']}')
        raise Exception('No files were found. Check log for details')
        
    for filename in dir_contents:
        logging.info(f'Processing file: {filename}')

        if filename.is_file() and filename.suffix.lower() in {'.doc', '.docx'}:
            if lo_docx_to_pdf(f'{str(filename)}', config.CONFIG['JOURNAL_DOCS_PATH']):
                logging.info(f'Converted {filename.stem} to a PDF successfully.')
                pdf_file = config.CONFIG['JOURNAL_DOCS_PATH'] + '/' + str(filename.stem) + '.pdf'

                if filename.stem[0:7] == 'Journal':
                    shutil.move(pdf_file, config.CONFIG['JOURNAL_DOCS_PATH'] + '/1.pdf')
                elif filename.stem[0:2] == 'MD':
                    shutil.move(pdf_file, config.CONFIG['JOURNAL_DOCS_PATH'] + '/2.pdf')
                elif filename.stem[0:7] == 'JOURNAL':
                    shutil.move(pdf_file, config.CONFIG['JOURNAL_DOCS_PATH'] + '/3.pdf')
                elif filename.stem[0:2] == 'ID':
                    shutil.move(pdf_file, config.CONFIG['JOURNAL_DOCS_PATH'] + '/4.pdf')
                elif filename.stem[0:3] == 'NPV':
                    shutil.move(pdf_file, config.CONFIG['JOURNAL_DOCS_PATH'] + '/5.pdf')
                else:
                    logging.error(f'{filename} not accounted for in the renaming process.')
                    raise Exception('Unexpected file. Check log for details.')
            else:
                logging.critical(f'Converting {filename} to a PDF failed.')
                raise Exception('PDF conversion failed. Check log for details.')
        else:
            logging.info(f'This is not a word file: {filename}')

    merged_document = merge_pdf_files(config.CONFIG['JOURNAL_DOCS_PATH'], config.CONFIG['PUBLISHED_JOURNALS_PATH'])

    if merged_document:
        logging.info('Commencing cleanup process')
        
        for filename in Path(config.CONFIG['JOURNAL_DOCS_PATH']).iterdir():
            os.unlink(filename)
            logging.info(f'deleted {filename}')
    else:
        raise Exception('Document merge failed. Check logs for details')

    session = requests.Session()
    session.headers.update({
        'Authorization': f'Bearer {config.CONFIG["WPDM_API_KEY"]}',
        'Content-type': 'application/json'
    })

    if config.CONFIG['ENVIRONMENT'] == 'PROD':
        if upload_journal(config.CONFIG['PUBLISHED_JOURNALS_PATH'], merged_document, config.CONFIG['HOST'], config.CONFIG['FTP_USERNAME'], config.CONFIG['FTP_PASSWORD']):
            
        else:
            logging.critical(f'{merged_document} failed to upload.')
            raise Exception('The document failed to upload. Check logs for details.')
    elif config.CONFIG['ENVIRONMENT'] == 'TEST':
        upload_journal_test(merged_document, config.CONFIG['FTP_DIR'], config.CONFIG['KEY_FILE'], config.CONFIG['CERT_FILE'], config.CONFIG['HOST'], config.CONFIG['FTP_USERNAME'], config.CONFIG['FTP_PASSWORD'], config.CONFIG['PUBLISHED_JOURNALS_PATH'])

    now = datetime.datetime.now()
    year_category = get_category(config.CONFIG['URL'], 0, str(now.year)) or create_category(config.CONFIG['URL'], datetime.datetime.now().strftime('%Y'), 0)
    month_category = get_category(config.CONFIG['URL'], year_category, str(now.strftime('%m - %B'))) or create_category(config.CONFIG['URL'], datetime.datetime.now().strftime('%m - %B'), year_category)
    journal_title = 'Journal Published ' + now.strftime('%d-%m-%y')
    journal_url = publish_journal(config.CONFIG['URL'], journal_title, [month_category], 'publish', config.CONFIG['PDF_ICON'], {'1': merged_document}, 13, ['guest'])
    logging.info(f'The journal was published at {journal_url}.')
            
if __name__ == '__main__':
    main()
    email_log(config.CONFIG['RECIPIENT'], config.CONFIG['RECIPIENT_NAME'])