"""Yayın sonrası duman testi (smoke test).

GÖREV T3.6 — tests/unit/test_smoke_test.py

Kullanım (yayındaki uygulamaya karşı):
    python scripts/smoke_test.py https://uygulama-adresi.onrender.com
"""

import sys
from collections.abc import Callable
from urllib.error import HTTPError
from urllib.request import urlopen

# Kontrol edilecek temel uç noktalar
ENDPOINTS = ("/health", "/", "/petitions", "/search")


def _http_get(url: str) -> tuple[int, str]:
    """Verilen adrese HTTP GET isteği atar ve (durum_kodu, gövde) döner."""
    try:
        # Render ücretsiz plan uyku modundan uyanması ~30-50 sn sürebilir
        with urlopen(url, timeout=60) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, body
    except HTTPError as exc:
        return exc.code, ""


def run_smoke_test(
    base_url: str,
    fetch_fn: Callable[[str], tuple[int, str]] | None = None,
) -> list[str]:
    """Temel uç noktaları kontrol eder; başarısız olanlar için hata listesi döner."""
    fetcher = fetch_fn or _http_get
    root = base_url.rstrip("/")
    errors: list[str] = []

    for path in ENDPOINTS:
        url = f"{root}{path}"
        try:
            status, body = fetcher(url)
        except Exception as exc:
            errors.append(f"{path}: bağlantı hatası ({exc})")
            continue

        if status != 200:
            errors.append(f"{path}: beklenen 200, gelen {status}")
        elif path == "/health" and '"ok"' not in body and "ok" not in body:
            errors.append("/health: yanıt içinde 'ok' bulunamadı")

    return errors


def main(argv: list[str] | None = None) -> int:
    """Komut satırından base_url alır; tüm kontroller geçerse 0, hata varsa 1 döner."""
    args = sys.argv[1:] if argv is None else argv
    if not args:
        print("Kullanım: python scripts/smoke_test.py <base_url>")
        return 1

    errors = run_smoke_test(args[0])
    if errors:
        for err in errors:
            print(f"HATA: {err}")
        return 1

    print("Duman testi geçti.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
