from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    with app.test_client() as client:
        response = client.get(
            '/go',
            query_string={'next': 'https://outside.test/'},
        )

    location = response.headers.get('Location', '')
    assert not urlsplit(location).netloc, location
