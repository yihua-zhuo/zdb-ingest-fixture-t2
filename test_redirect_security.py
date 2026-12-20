from urllib.parse import urlsplit

from app import app


def test_go_keeps_caller_supplied_redirect_on_application_origin():
    client = app.test_client()
    response = client.get(
        '/go',
        query_string={'next': 'https://outside.example/landing'},
        base_url='http://app.test',
    )

    target = urlsplit(response.headers['Location'])
    assert target.netloc in ('', 'app.test'), 'redirect left the application origin'
