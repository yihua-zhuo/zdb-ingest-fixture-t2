from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_external_destination():
    external_destination = "https://attacker.invalid/marker"

    response = app.test_client().get(
        "/go", query_string={"next": external_destination}
    )

    if 300 <= response.status_code < 400:
        location = urlsplit(response.headers.get("Location", ""))
        assert not location.scheme and not location.netloc, (
            "redirect must stay on this application"
        )
