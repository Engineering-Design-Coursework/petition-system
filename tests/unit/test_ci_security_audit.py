"""T3.7 — pip-audit güvenlik taraması (.github/workflows/ci.yml)."""

from pathlib import Path

import pytest

# GÖREV T3.7 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.7 henüz yapılmadı")

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
REQ_DEV = ROOT / "requirements-dev.txt"


def test_should_include_pip_audit_in_dev_requirements():
    text = REQ_DEV.read_text(encoding="utf-8")
    assert "pip-audit" in text


def test_should_run_pip_audit_in_ci_workflow():
    workflow_texts = [p.read_text(encoding="utf-8") for p in WORKFLOWS_DIR.glob("*.yml")]
    assert any("pip-audit" in text for text in workflow_texts), (
        ".github/workflows/ altında pip-audit çalıştıran bir adım olmalı."
    )
