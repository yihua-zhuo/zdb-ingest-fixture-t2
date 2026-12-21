from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_host():
    response = app.test_client().get('/go', query_string={'next': 'https://example.invalid/marker'})

    target = urlsplit(response.headers.get('Location', ''))
    assert target.scheme == '' and target.netloc == '', 'redirect target must stay on this host'
