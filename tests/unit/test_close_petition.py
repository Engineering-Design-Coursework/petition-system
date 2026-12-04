"""T3.1 — Kampanyayı kapatma (PetitionService.close, close_petition). Birim testleri."""

import pytest

from app.domain.eligibility import SignBlockReason
from app.domain.errors import NotAuthorizedError, NotEligibleError, PetitionNotFoundError
from app.domain.models import PetitionStatus
from app.repositories.firestore import FirestorePetitionRepository
from app.services.petition_service import PetitionService
from app.services.signature_service import SignatureService
from tests.helpers import EMAIL_USER, PHONE_USER, make_petition
from tests.unit.test_firestore_repository import FakeDocument, FakeFirestoreClient

# GÖREV T3.1 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.1 henüz yapılmadı")


class _UpdatableFakeDocument(FakeDocument):
    def update(self, changes):
        self._store[self.id] = {**self._store[self.id], **changes}


class _UpdatableFakeClient(FakeFirestoreClient):
    def collection(self, name):
        col = super().collection(name)
        orig_document = col.document

        def document(doc_id=None):
            doc = orig_document(doc_id)
            return _UpdatableFakeDocument(doc._store, doc.id)

        col.document = document
        return col


def test_should_close_open_petition_in_memory_repository(repo):
    # Arrange
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    # Act
    closed = repo.close_petition(saved.id)

    # Assert
    assert closed.status == PetitionStatus.CLOSED
    assert repo.get_petition(saved.id).status == PetitionStatus.CLOSED


def test_should_be_idempotent_when_closing_already_closed_petition(repo):
    # Arrange
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid, status=PetitionStatus.CLOSED))

    # Act
    closed = repo.close_petition(saved.id)

    # Assert
    assert closed.status == PetitionStatus.CLOSED


def test_should_raise_not_found_when_closing_missing_petition_in_memory(repo):
    with pytest.raises(PetitionNotFoundError):
        repo.close_petition("olmayan-id")


def test_should_close_open_petition_in_firestore_repository():
    # Arrange
    firestore_repo = FirestorePetitionRepository(_UpdatableFakeClient())
    saved = firestore_repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    # Act
    closed = firestore_repo.close_petition(saved.id)

    # Assert
    assert closed.status == PetitionStatus.CLOSED
    assert firestore_repo.get_petition(saved.id).status == PetitionStatus.CLOSED


def test_should_raise_not_found_when_closing_missing_petition_in_firestore():
    firestore_repo = FirestorePetitionRepository(_UpdatableFakeClient())
    with pytest.raises(PetitionNotFoundError):
        firestore_repo.close_petition("olmayan-id")


def test_should_allow_owner_to_close_petition(repo, clock):
    # Arrange
    service = PetitionService(repo, clock)
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    # Act
    closed = service.close(EMAIL_USER, saved.id)

    # Assert
    assert closed.status == PetitionStatus.CLOSED
    assert repo.get_petition(saved.id).status == PetitionStatus.CLOSED


def test_should_reject_non_owner_closing_petition(repo, clock):
    # Arrange
    service = PetitionService(repo, clock)
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))

    # Act & Assert
    with pytest.raises(NotAuthorizedError):
        service.close(PHONE_USER, saved.id)
    assert repo.get_petition(saved.id).status == PetitionStatus.OPEN


def test_should_raise_not_found_when_service_closes_missing_petition(repo, clock):
    service = PetitionService(repo, clock)
    with pytest.raises(PetitionNotFoundError):
        service.close(EMAIL_USER, "yok-999")


def test_should_block_signing_after_owner_closes_petition(repo, clock):
    # Arrange
    petition_svc = PetitionService(repo, clock)
    signature_svc = SignatureService(repo, clock)
    saved = repo.add_petition(make_petition(owner_uid=EMAIL_USER.uid))
    petition_svc.close(EMAIL_USER, saved.id)

    # Act & Assert
    with pytest.raises(NotEligibleError) as exc_info:
        signature_svc.sign(PHONE_USER, saved.id)
    assert exc_info.value.reason == SignBlockReason.PETITION_CLOSED
