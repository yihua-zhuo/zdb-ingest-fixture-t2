from urllib.parse import urlsplit

from app import app


def test_go_redirect_rejects_an_external_destination():
    with app.test_client() as client:
        ordinary = client.get('/go')
        assert 300 <= ordinary.status_code < 400
        assert ordinary.headers.get('Location') == '/'

        attack_target = 'https://attacker.invalid/marker'
        attacked = client.get('/go', query_string={'next': attack_target})
        location = attacked.headers.get('Location', '')
        assert (
            not 300 <= attacked.status_code < 400
            or urlsplit(location).netloc != 'attacker.invalid'
        ), 'redirect sent user to attacker.invalid'
