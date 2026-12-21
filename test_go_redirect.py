from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    response = app.test_client().get(
        '/go', query_string={'next': 'https://example.invalid/marker'}
    )

    assert response.status_code < 500, 'redirect endpoint failed unexpectedly'

    if 300 <= response.status_code < 400:
        target = urlsplit(urljoin(response.request.url, response.headers.get('Location', '')))
        request_origin = urlsplit(response.request.url)
        assert (target.scheme, target.netloc) == (
            request_origin.scheme,
            request_origin.netloc,
        ), 'redirect left application origin'
