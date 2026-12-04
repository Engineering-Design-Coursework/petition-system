"""T3.3 — Mutation testing yapılandırması (mutmut)."""

from pathlib import Path

import pytest

# GÖREV T3.3 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.3 henüz yapılmadı")

ROOT = Path(__file__).resolve().parents[2]
PYPROJECT_FILE = ROOT / "pyproject.toml"
WORKFLOWS_DIR = ROOT / ".github" / "workflows"


def test_should_define_mutmut_configuration_in_pyproject():
    text = PYPROJECT_FILE.read_text(encoding="utf-8")
    assert "[tool.mutmut]" in text
    assert "app/domain" in text or "app" in text


def test_should_have_workflow_step_running_mutmut():
    workflow_texts = [p.read_text(encoding="utf-8") for p in WORKFLOWS_DIR.glob("*.yml")]
    assert any("mutmut" in text for text in workflow_texts), (
        ".github/workflows/ altında mutmut çalıştıran bir adım olmalı."
    )
