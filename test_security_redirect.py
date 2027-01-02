from urllib.parse import urlsplit

from app import app


def test_go_allows_local_redirects_but_rejects_external_hosts():
    attacker_url = 'https://attacker.invalid/marker'

    with app.test_client() as client:
        ordinary_response = client.get('/go', query_string={'next': '/catalog'})
        assert ordinary_response.status_code == 302
        ordinary_destination = urlsplit(ordinary_response.headers['Location'])
        assert ordinary_destination.path == '/catalog'
        assert ordinary_destination.hostname in (None, 'localhost')

        attack_response = client.get('/go', query_string={'next': attacker_url})
        attack_destination = urlsplit(attack_response.headers.get('Location', ''))
        assert attack_destination.hostname != 'attacker.invalid', (
            'external redirect was accepted'
        )
