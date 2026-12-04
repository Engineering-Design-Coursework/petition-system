"""T3.5 — Playwright uçtan uca (E2E) testler (tests/e2e/).

Demo modunda yerel sunucuya karşı temel kullanıcı akışını (giriş -> kampanya aç ->
imza at -> mükerrer imza engeli -> arama) gerçek tarayıcıda doğrular.
"""

from importlib.util import find_spec
from pathlib import Path

import pytest

# GÖREV T3.5 — Playwright E2E kurulumunu ve testini doğrulayınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.5 henüz yapılmadı")

ROOT = Path(__file__).resolve().parents[2]
HAS_PLAYWRIGHT = find_spec("playwright") is not None


def test_should_configure_playwright_in_dev_dependencies_or_workflow():
    files = [
        ROOT / "requirements-dev.txt",
        ROOT / "pyproject.toml",
        *(ROOT / ".github" / "workflows").glob("*.yml"),
    ]
    combined = "\n".join(p.read_text(encoding="utf-8") for p in files if p.exists())
    assert "playwright" in combined.lower(), (
        "requirements-dev.txt, pyproject.toml veya CI workflow'unda playwright tanımlı olmalı."
    )


@pytest.mark.skipif(not HAS_PLAYWRIGHT, reason="playwright paketi kurulu değil")
def test_should_complete_create_sign_duplicate_and_search_flow_in_browser():
    import socket
    import threading
    import time

    import uvicorn
    from playwright.sync_api import sync_playwright

    from app.config import Settings
    from app.main import create_app

    # Boş bir yerel port seç
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    app = create_app(settings=Settings(base_url=base_url))
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        # Sunucunun dinlemeye başlamasını bekle
        for _ in range(50):
            if server.started:
                break
            time.sleep(0.05)

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()

            # 1) Giriş (demo modu — ilk doğrulanmış kullanıcı)
            page.goto(f"{base_url}/login")
            page.locator("form button[type='submit']").first.click()

            # 2) Yeni kampanya oluştur
            page.goto(f"{base_url}/petitions/new")
            page.fill("#title", "Kampüs kütüphanesi 24 saat açık olsun")
            page.fill(
                "#description",
                "Sınav dönemlerinde öğrencilerin rahat çalışabilmesi için "
                "kütüphanenin 24 saat açık kalmasını istiyoruz.",
            )
            page.fill("#goal", "100")
            page.click("button[type='submit']")
            page.wait_for_url(f"{base_url}/petitions/*")

            # 3) İmza at ve ilerleme çubuğunun 1 olduğunu gör
            page.click("button:has-text('Bu kampanyayı imzala')")
            assert page.locator("#progress").get_attribute("data-count") == "1"

            # 4) İkinci kez imza atmayı dene -> mükerrer imza engeli
            page.click("button:has-text('Bu kampanyayı imzala')")
            assert page.locator("[data-error]").is_visible()

            # 5) Arama sayfasında kampanyayı bul
            page.goto(f"{base_url}/search?q=kutuphane")
            assert "Kampüs kütüphanesi 24 saat açık olsun" in page.content()

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5)
