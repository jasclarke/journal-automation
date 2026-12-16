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