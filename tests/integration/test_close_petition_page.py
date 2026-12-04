"""T3.1 — Kampanya kapatma sayfası (POST /petitions/{id}/close). Entegrasyon testleri."""

import pytest

from app.domain.models import PetitionStatus
from tests.helpers import EMAIL_USER, login, make_petition

# GÖREV T3.1 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.1 henüz yapılmadı")


def test_should_redirect_to_login_when_anonymous_user_closes_petition(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    response = client.post(f"/petitions/{saved.id}/close", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"].startswith("/login")


def test_should_show_close_form_only_to_owner_while_open(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    # Anonim kullanıcı kapatma formunu görmemeli
    anon_html = client.get(f"/petitions/{saved.id}").text
    assert "data-close-form" not in anon_html

    # Başka kullanıcı kapatma formunu görmemeli
    login(client, "token-phone")
    other_html = client.get(f"/petitions/{saved.id}").text
    assert "data-close-form" not in other_html

    # Sahip kapatma formunu görmeli
    login(client, "token-email")
    owner_html = client.get(f"/petitions/{saved.id}").text
    assert "data-close-form" in owner_html


def test_should_close_petition_when_owner_submits_close_form(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))
    login(client, "token-email")

    response = client.post(f"/petitions/{saved.id}/close", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == f"/petitions/{saved.id}?closed=1"
    assert repo.get_petition(saved.id).status == PetitionStatus.CLOSED

    detail = client.get(response.headers["location"])
    assert detail.status_code == 200
    assert "data-message" in detail.text
    assert 'data-status="closed"' in detail.text
    assert "data-close-form" not in detail.text


def test_should_return_403_when_non_owner_posts_close(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))
    login(client, "token-phone")

    response = client.post(f"/petitions/{saved.id}/close", follow_redirects=False)

    assert response.status_code == 403
    assert "data-error" in response.text
    assert repo.get_petition(saved.id).status == PetitionStatus.OPEN


def test_should_return_404_when_closing_nonexistent_petition(client):
    login(client, "token-email")

    response = client.post("/petitions/yok-999/close", follow_redirects=False)

    assert response.status_code == 404
