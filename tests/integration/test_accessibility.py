"""T3.8 — Erişilebilirlik kontrolü (app/templates/ ARIA ve etiketler).

WCAG 2.1 temel kontrolleri: Türkçe dil özniteliği, ana içeriğe atlama bağlantısı,
etiketli gezinme çubuğu, erişilebilir ilerleme çubuğu ve canlı hata/bildirim bölgeleri.
"""

from html.parser import HTMLParser

import pytest

from tests.helpers import EMAIL_USER, login, make_petition

# GÖREV T3.8 — şablonları düzeltince BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.8 henüz yapılmadı")


class _TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags: list[tuple[str, dict[str, str | None]]] = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag.lower(), dict(attrs)))


def _parse_tags(html: str) -> list[tuple[str, dict[str, str | None]]]:
    parser = _TagCollector()
    parser.feed(html)
    return parser.tags


@pytest.mark.parametrize("path", ["/", "/petitions", "/search", "/login"])
def test_should_have_skip_link_main_landmark_and_labeled_nav(client, path):
    html = client.get(path).text
    tags = _parse_tags(html)

    assert any(tag == "html" and attrs.get("lang") == "tr" for tag, attrs in tags)
    assert any(tag == "a" and attrs.get("href") == "#main" for tag, attrs in tags), (
        f"{path}: ana içeriğe atlama linki (<a href='#main'>) eksik."
    )
    assert any(tag == "main" and attrs.get("id") == "main" for tag, attrs in tags), (
        f"{path}: <main id='main'> eksik."
    )
    assert any(tag == "nav" and attrs.get("aria-label") for tag, attrs in tags), (
        f"{path}: <nav aria-label='...'> eksik."
    )


def test_should_expose_accessible_progress_bar_with_aria_live(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))
    html = client.get(f"/petitions/{saved.id}/progress").text
    tags = _parse_tags(html)

    assert any(
        tag == "div" and attrs.get("id") == "progress" and attrs.get("aria-live") == "polite"
        for tag, attrs in tags
    ), "partials/progress.html içinde #progress üzerinde aria-live='polite' olmalı."
    assert any(tag == "progress" and attrs.get("aria-label") for tag, attrs in tags), (
        "partials/progress.html içinde <progress aria-label='...'> olmalı."
    )


def test_should_mark_form_and_detail_errors_with_role_alert(client, repo):
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))
    login(client, "token-unverified")

    # Doğrulanmamış kullanıcı imza atınca detay sayfasında role="alert" görünmeli
    sign_resp = client.post(f"/petitions/{saved.id}/sign", follow_redirects=False)
    detail_tags = _parse_tags(sign_resp.text)
    assert any("data-error" in attrs and attrs.get("role") == "alert" for _, attrs in detail_tags), (
        "detail.html içindeki [data-error] öğesinde role='alert' olmalı."
    )

    # Geçersiz kampanya formu gönderilince new.html'deki hata mesajlarında role="alert" görünmeli
    login(client, "token-email")
    form_resp = client.post("/petitions", data={"title": "kısa", "description": "kısa", "goal": "1"})
    form_tags = _parse_tags(form_resp.text)
    assert any("data-error" in attrs and attrs.get("role") == "alert" for _, attrs in form_tags), (
        "petitions/new.html içindeki [data-error] öğelerinde role='alert' olmalı."
    )
