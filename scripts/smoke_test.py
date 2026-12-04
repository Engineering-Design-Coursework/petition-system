"""Yayın sonrası duman testi (smoke test).

GÖREV T3.6 — tests/unit/test_smoke_test.py

Kullanım (yayındaki uygulamaya karşı):
    python scripts/smoke_test.py https://uygulama-adresi.onrender.com
"""

import sys
from collections.abc import Callable


def run_smoke_test(
    base_url: str,
    fetch_fn: Callable[[str], tuple[int, str]] | None = None,
) -> list[str]:
    """Temel uç noktaları kontrol eder ve başarısız olanlar için hata mesajı listesi döner.

    Kontrol edilen uç noktalar (base_url sonundaki '/' kırpılır):
      - GET /health     -> 200 ve gövdede '"ok"' (veya JSON {"status": "ok"})
      - GET /           -> 200
      - GET /petitions  -> 200
      - GET /search     -> 200

    `fetch_fn(url)` verilmezse urllib.request ile gerçek HTTP GET isteği yapar ve
    (status_code, body_text) çifti döner. Testler ağa çıkmamak için sahte `fetch_fn` verir.
    İstek sırasında istisna (ör. bağlantı hatası) oluşursa hata listesine eklenir.
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Komut satırından base_url alır; tüm kontroller geçerse 0, hata varsa 1 döner."""
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
