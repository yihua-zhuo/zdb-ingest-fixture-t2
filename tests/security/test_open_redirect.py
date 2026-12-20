from urllib.parse import urljoin, urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_host():
    base_url = "http://app.test"
    external_url = "https://outside.invalid/"

    with app.test_client() as client:
        response = client.get(
            "/go",
            query_string={"next": external_url},
            base_url=base_url,
        )

    redirect_target = response.headers.get("Location", "/")
    target = urlsplit(urljoin(base_url + "/", redirect_target))
    expected_host = urlsplit(base_url).netloc

    assert target.netloc == expected_host, (
        "redirect target must stay on the application host"
    )
