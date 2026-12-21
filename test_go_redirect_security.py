from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_destination():
    response = app.test_client().get(
        '/go', query_string={'next': 'https://external.test/marker'}
    )

    location = response.headers.get('Location', '')
    destination_host = urlsplit(location).hostname
    assert (
        not 300 <= response.status_code < 400
        or destination_host in (None, 'localhost')
    ), 'external redirect destination was accepted'
