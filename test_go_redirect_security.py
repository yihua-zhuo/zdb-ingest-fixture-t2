from urllib.parse import urlparse

from app import app


def test_go_allows_local_redirects_but_rejects_external_destination():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/welcome'})
    assert ordinary.status_code == 302
    assert ordinary.headers['Location'] == '/welcome'

    attack_destination = 'https://outside.invalid/marker'
    attack = client.get('/go', query_string={'next': attack_destination})
    location = attack.headers.get('Location', '')
    assert not urlparse(location).netloc, f'unvalidated external redirect: {location}'
