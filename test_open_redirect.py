from urllib.parse import urljoin, urlparse

from app import app


def test_go_does_not_redirect_to_external_url():
    with app.test_client() as client:
        response = client.get(
            '/go', query_string={'next': 'https://example.invalid/'}
        )

    location = response.headers.get('Location')
    if location is not None:
        destination = urlparse(urljoin('http://localhost/', location))
        assert destination.netloc == 'localhost', (
            f'external redirect allowed: {location}'
        )
