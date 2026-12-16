# test_publisher.py

import config
import publisher
import pytest
import requests
import responses

from unittest.mock import MagicMock

BASE_URL = 'http://localhost/wpdm/api'

@responses.activate
def test_get_category():
    responses.get(
        BASE_URL + '/categories?orderby=term_id&order=DESC&parent=2',
        json=[
                {
                    'term_id': 5,
                    'name': 'December',
                    'parent': 2
                },
                {
                    'term_id': 4,
                    'name': 'January',
                    'parent': 2
                }
            ],
        status=200
    )

    assert publisher.get_category(requests.Session(), BASE_URL, 2, 'December') == 5

@responses.activate
def test_get_category_exception():
    responses.get(BASE_URL + '/categories?orderby=term_id&order=DESC&parent=2', status=500)

    with pytest.raises(requests.RequestException):
        publisher.get_category(requests.Session(), BASE_URL, 2, 'December')

@responses.activate
def test_create_category():
    responses.post(
        BASE_URL + '/categories',
        json={'name': '2027', 'term_id': 10},
        status=200
    )

    assert publisher.create_category(requests.Session(), BASE_URL, '2027', 0) == 10

@responses.activate
def test_create_category_exception():
    responses.post(BASE_URL + '/categories', status=500)

    with pytest.raises(requests.RequestException):
        publisher.create_category(requests.Session(), BASE_URL, '2027', 0)


@responses.activate
def test_publish_journal():
    permalink = 'http://localhost/download/journal-published-16-12-26/'

    responses.post(
        BASE_URL + '/packages',
        json={'permalink': permalink, 'categories': [5]},
        status=200
    )

    wpdm = config.WpdmConfig(BASE_URL, '123456', f'{BASE_URL}/icons/pdf.svg')
    files = {'1': 'Published_16_12_26'}

    assert publisher.publish_journal(requests.Session(), wpdm, 'Published_16_12_26', [5], 'published', files, 1, ['guest']) == permalink

@responses.activate
def test_publish_journal_exception():
    responses.post(BASE_URL + '/packages', status=500)

    with pytest.raises(requests.RequestException):
        publisher.create_category(requests.Session(), BASE_URL, '2027', 0)


def test_upload_journal(tmp_path, monkeypatch):
    file_name = 'Journal 2114.pdf'
    file_contents = b'journal contents'
    (tmp_path / file_name).write_bytes(file_contents)

    ftp_connection = MagicMock()
    ftp = ftp_connection.__enter__.return_value
    uploaded_files = []
    ftp.storbinary.side_effect = lambda command, journal: uploaded_files.append(
        (command, journal.read())
    )
    ftp_tls = MagicMock(return_value=ftp_connection)
    monkeypatch.setattr(publisher, 'FTP_TLS', ftp_tls)
    ftp_config = config.FtpConfig('localhost', tmp_path, 'user', 'password', None, None)

    publisher.upload_journal(tmp_path, file_name, ftp_config)

    ftp_tls.assert_called_once_with('localhost', 'user', 'password')
    ftp.prot_p.assert_called_once_with()
    assert uploaded_files == [(f'STOR {file_name}', file_contents)]


def test_upload_journal_file_not_found(tmp_path, monkeypatch):
    ftp_connection = MagicMock()
    ftp = ftp_connection.__enter__.return_value
    monkeypatch.setattr(publisher, 'FTP_TLS', MagicMock(return_value=ftp_connection))
    ftp_config = config.FtpConfig('localhost', tmp_path, 'user', 'password', None, None)

    with pytest.raises(FileNotFoundError):
        publisher.upload_journal(tmp_path, 'missing.pdf', ftp_config)

    ftp.storbinary.assert_not_called()
