"""T3.6 — Render yayın duman testi (scripts/smoke_test.py). Sahte HTTP istemcisi, ağsız."""

import pytest

from scripts.smoke_test import main, run_smoke_test

# GÖREV T3.6 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.6 henüz yapılmadı")


def test_should_return_no_errors_when_all_endpoints_are_healthy():
    # Arrange
    visited = []

    def fake_fetch(url: str) -> tuple[int, str]:
        visited.append(url)
        if url.endswith("/health"):
            return 200, '{"status": "ok"}'
        return 200, "<html>ok</html>"

    # Act
    errors = run_smoke_test("https://example.onrender.com/", fetch_fn=fake_fetch)

    # Assert
    assert errors == []
    assert "https://example.onrender.com/health" in visited
    assert "https://example.onrender.com/" in visited
    assert "https://example.onrender.com/petitions" in visited
    assert "https://example.onrender.com/search" in visited


def test_should_report_error_when_health_returns_non_200_or_bad_body():
    def fake_fetch(url: str) -> tuple[int, str]:
        if url.endswith("/health"):
            return 503, "service unavailable"
        return 200, "<html>ok</html>"

    errors = run_smoke_test("https://example.onrender.com", fetch_fn=fake_fetch)

    assert len(errors) == 1
    assert "/health" in errors[0]


def test_should_report_error_when_request_raises_exception():
    def fake_fetch(url: str) -> tuple[int, str]:
        if url.endswith("/petitions"):
            raise ConnectionError("zaman aşımı")
        if url.endswith("/health"):
            return 200, '{"status": "ok"}'
        return 200, "<html>ok</html>"

    errors = run_smoke_test("https://example.onrender.com", fetch_fn=fake_fetch)

    assert len(errors) == 1
    assert "/petitions" in errors[0]


def test_should_return_nonzero_exit_code_when_url_argument_is_missing():
    assert main([]) == 1
