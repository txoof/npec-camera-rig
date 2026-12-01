import pytest
from fastapi.testclient import TestClient

from npec_rig.app import app

pytestmark = pytest.mark.unit

client = TestClient(app)


def test_a_chosen_colour_is_kept() -> None:
    # Not the default (Green), so the test fails if nothing is saved.
    response = client.put("/api/tab-colour", json={"colour": "Purple"})

    assert response.status_code == 200
    assert client.get("/api/tab-colour").json()["colour"] == "Purple"


@pytest.mark.parametrize("body", [{"colour": "Chartreuse"}, {"colour": ""}, {}])
def test_a_colour_outside_the_choices_is_refused_and_nothing_changes(body) -> None:
    client.put("/api/tab-colour", json={"colour": "Navy"})

    response = client.put("/api/tab-colour", json=body)

    assert 400 <= response.status_code < 500
    assert client.get("/api/tab-colour").json()["colour"] == "Navy"


def test_the_icon_is_the_leaf_in_the_saved_colours_for_a_light_and_a_dark_tab() -> None:
    """Hex values read off the picture Aaron approved (#617), not computed from the palette."""
    client.put("/api/tab-colour", json={"colour": "Maroon"})

    response = client.get("/favicon.svg")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")
    assert "#7f1d1d" in response.text  # on a light tab
    assert "#e57373" in response.text  # on a dark tab
    assert "prefers-color-scheme: dark" in response.text


def test_without_a_saved_colour_the_icon_is_the_green_leaf() -> None:
    response = client.get("/favicon.svg")

    assert "#1e6b2a" in response.text
    assert "#81c784" in response.text


def test_a_page_links_the_saved_colours_icon_and_its_title_starts_with_the_rig_name() -> None:
    import re
    import socket

    client.put("/api/tab-colour", json={"colour": "Orange"})

    html = client.get("/gallery").text

    assert '<link rel="icon" href="/favicon.svg?colour=Orange"' in html
    # The rig's name leads: a tab cuts its title off at the right.
    assert re.search(rf"<title>{re.escape(socket.gethostname())}\b", html)


def test_the_old_environment_setting_no_longer_changes_the_icon(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NPEC_RIG_ENVIRONMENT", "development")

    html = client.get("/gallery").text

    assert '<link rel="icon" href="/favicon.svg?colour=Green"' in html


def test_the_icon_is_the_green_leaf_when_the_database_cannot_be_read(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """Every page still opens then, so the icon the page asks for must not be an error (review of #617)."""
    monkeypatch.setenv("NPEC_RIG_DB_PATH", str(tmp_path))  # a folder, not a database

    response = client.get("/favicon.svg")

    assert response.status_code == 200
    assert "#1e6b2a" in response.text
