from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_destination():
    response = app.test_client().get(
        '/go',
        query_string={'next': 'https://example.invalid/marker'},
        follow_redirects=False,
    )

    location = response.headers.get('Location', '')
    assert not location or urlsplit(location).netloc == '', (
        'external redirect destination was accepted'
    )
