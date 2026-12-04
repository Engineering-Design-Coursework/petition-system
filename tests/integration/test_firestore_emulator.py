"""T3.4 — Firestore Emulator entegrasyon testleri (tests/integration/).

Kullanım (Firebase CLI kuruluysa):
    firebase emulators:exec --only firestore "pytest tests/integration/test_firestore_emulator.py"
"""

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.domain.errors import AlreadySignedError
from app.domain.models import Signature
from app.repositories.firestore import FirestorePetitionRepository
from tests.helpers import FIXED_NOW, make_petition

# GÖREV T3.4 — emülatörde doğrulayıp belgelendirince BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.4 henüz yapılmadı")

ROOT = Path(__file__).resolve().parents[2]
HAS_EMULATOR = bool(os.getenv("FIRESTORE_EMULATOR_HOST"))


def test_should_document_firestore_emulator_usage():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    strategy = (ROOT / "docs" / "TEST_STRATEGY.md").read_text(encoding="utf-8")
    assert "FIRESTORE_EMULATOR_HOST" in readme or "FIRESTORE_EMULATOR_HOST" in strategy, (
        "README.md veya docs/TEST_STRATEGY.md içinde Firestore Emulator çalıştırma komutu belgelenmeli."
    )


@pytest.mark.skipif(not HAS_EMULATOR, reason="FIRESTORE_EMULATOR_HOST ayarlı değil")
def test_should_persist_and_prevent_concurrent_duplicate_signatures_in_emulator():
    from google.cloud import firestore

    client = firestore.Client(project="demo-petition-system")
    repo = FirestorePetitionRepository(client)

    saved = repo.add_petition(make_petition(owner_uid="emu-owner"))
    fetched = repo.get_petition(saved.id)
    assert fetched is not None
    assert fetched.title == saved.title

    sig = Signature(petition_id=saved.id, uid="emu-signer", signed_at=FIXED_NOW)

    def attempt_sign():
        try:
            return ("ok", repo.add_signature(sig))
        except AlreadySignedError:
            return ("dup", None)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt_sign(), range(2)))

    outcomes = sorted(r[0] for r in results)
    assert outcomes == ["dup", "ok"]
    assert repo.get_petition(saved.id).signature_count == 1
