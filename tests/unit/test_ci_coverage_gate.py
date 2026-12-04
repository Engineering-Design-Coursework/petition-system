"""T3.2 — Coverage kapısı (%85) (.github/workflows/ci.yml, pyproject.toml)."""

import re
from pathlib import Path

import pytest

# GÖREV T3.2 — kodu yazınca BU SATIRI SİL:
pytestmark = pytest.mark.xfail(strict=True, reason="T3.2 henüz yapılmadı")

ROOT = Path(__file__).resolve().parents[2]
CI_FILE = ROOT / ".github" / "workflows" / "ci.yml"
PYPROJECT_FILE = ROOT / "pyproject.toml"


def test_should_enforce_branch_coverage_and_85_percent_gate():
    ci_text = CI_FILE.read_text(encoding="utf-8")
    pyproject_text = PYPROJECT_FILE.read_text(encoding="utf-8")

    assert "--cov-branch" in ci_text
    assert "--cov=" in ci_text

    ci_match = re.search(r"--cov-fail-under[=\s]+(\d+)", ci_text)
    toml_match = re.search(r"^\s*fail_under\s*=\s*(\d+)", pyproject_text, re.MULTILINE)

    threshold = int(ci_match.group(1)) if ci_match else (int(toml_match.group(1)) if toml_match else 0)
    assert threshold >= 85, "CI veya pyproject.toml içinde en az %85 coverage kapısı tanımlı olmalı."
