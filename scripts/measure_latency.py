"""Yerel yanıt süresi ölçümü (T4.2 — NFR-3: sayfalar yerelde < 500 ms yanıt verir).

Demo modunda yerel bir uvicorn sunucusu başlatır, 20 örnek kampanya yükler,
her temel uç noktaya 20 istek atıp ortalama, medyan (p50), p95 ve en yüksek
yanıt sürelerini milisaniye cinsinden raporlar.

Kullanım:
    python scripts/measure_latency.py
"""

import socket
import statistics
import sys
import threading
import time
from datetime import UTC, datetime, timedelta
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener

import uvicorn

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.auth.demo import DEMO_USERS  # noqa: E402
from app.config import Settings  # noqa: E402
from app.domain.models import Petition, PetitionStatus  # noqa: E402
from app.main import create_app  # noqa: E402
from app.repositories.memory import InMemoryPetitionRepository  # noqa: E402

LIMIT_MS = 500.0
SAMPLES = 20


class _NoRedirect(HTTPRedirectHandler):
    """303 yönlendirmelerini takip etmeden doğrudan ilk yanıt süresini ölçer."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _seed_repo(repo: InMemoryPetitionRepository, owner_uid: str, count: int = 20) -> None:
    now = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
    for i in range(count):
        repo.add_petition(
            Petition(
                id="",
                title=f"Kampüse güvenli bisiklet yolu #{i + 1}",
                description=(
                    "Kampüs içinde öğrencilerin güvenli ulaşımı için ayrılmış bisiklet yolu "
                    "yapılmasını ve aydınlatmanın artırılmasını talep ediyoruz."
                ),
                goal=100,
                owner_uid=owner_uid,
                created_at=now - timedelta(minutes=i),
                status=PetitionStatus.OPEN,
                signature_count=i,
            )
        )


def _measure(opener, url: str, data: bytes | None = None, runs: int = SAMPLES) -> list[float]:
    times_ms: list[float] = []
    for _ in range(runs):
        req = Request(url, data=data, method="POST" if data is not None else "GET")
        start = time.perf_counter()
        try:
            with opener.open(req, timeout=5) as resp:
                resp.read()
        except Exception as exc:
            # 303 redirect _NoRedirect tarafından HTTPError olarak yükselir; geçerli yanıttır
            if getattr(exc, "code", None) not in (302, 303):
                raise
        times_ms.append((time.perf_counter() - start) * 1000)
    return times_ms


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # İlk doğrulanmış demo kullanıcıyı bul
    token, demo_user = next((t, u) for t, u in DEMO_USERS.items() if u.is_verified)

    repo = InMemoryPetitionRepository()
    _seed_repo(repo, owner_uid=demo_user.uid, count=SAMPLES)

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    app = create_app(settings=Settings(base_url=base_url), repo=repo)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        for _ in range(50):
            if server.started:
                break
            time.sleep(0.05)

        jar = CookieJar()
        opener = build_opener(HTTPCookieProcessor(jar), _NoRedirect())

        # Oturum aç (giriş gerektiren /petitions/new ve kapatma gibi uç noktalar için)
        login_data = urlencode({"id_token": token}).encode()
        _measure(opener, f"{base_url}/session", data=login_data, runs=1)

        # Isınma isteği
        _measure(opener, f"{base_url}/health", runs=2)

        endpoints = [
            ("GET /health", f"{base_url}/health", None),
            ("GET /", f"{base_url}/", None),
            ("GET /petitions", f"{base_url}/petitions", None),
            ("GET /petitions/new", f"{base_url}/petitions/new", None),
            ("GET /petitions/1", f"{base_url}/petitions/1", None),
            ("GET /petitions/1/progress", f"{base_url}/petitions/1/progress", None),
            ("GET /search?q=kampus", f"{base_url}/search?q=kampus", None),
            ("GET /login", f"{base_url}/login", None),
            ("POST /petitions/1/close", f"{base_url}/petitions/1/close", b""),
        ]

        print(f"Yerel yanıt süresi ölçümü ({SAMPLES} istek/uç nokta, sınır: < {LIMIT_MS:.0f} ms)\n")
        print("| Uç nokta | Ortalama (ms) | Medyan p50 (ms) | p95 (ms) | Maks (ms) | Durum |")
        print("|---|---:|---:|---:|---:|---|")

        all_ok = True
        for label, url, payload in endpoints:
            samples = sorted(_measure(opener, url, data=payload))
            avg_ms = statistics.mean(samples)
            p50_ms = statistics.median(samples)
            p95_ms = samples[int(len(samples) * 0.95) - 1]
            max_ms = samples[-1]
            passed = max_ms < LIMIT_MS
            all_ok = all_ok and passed
            status = "✅ < 500 ms" if passed else "❌ >= 500 ms"
            print(f"| `{label}` | {avg_ms:.2f} | {p50_ms:.2f} | {p95_ms:.2f} | {max_ms:.2f} | {status} |")

        print("\nSonuç:", "NFR-3 SAĞLANDI ✅" if all_ok else "NFR-3 BAŞARISIZ ❌")
        return 0 if all_ok else 1
    finally:
        server.should_exit = True
        thread.join(timeout=5)


if __name__ == "__main__":
    sys.exit(main())
