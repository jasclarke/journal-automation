# test_publisher.py

import config
import publisher
import pytest
import requests
import responses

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