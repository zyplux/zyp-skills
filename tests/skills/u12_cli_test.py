"""Common CLI tests for skills whose SKILL.md declares ``metadata.kind: cli``.

Prompt-only skills (kind == 'prompt', or omitted — prompt is the default) are
ignored here; they don't have an executable to exercise. The kind ⇔ file-layout
invariant is enforced by ``tests/u14_skills_valid_test.py``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from skills_ref import SkillError, read_properties

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import ModuleType

    from typer.testing import CliRunner

SKILLS_DIR = Path(__file__).resolve().parents[2] / "skills"


def _is_cli(skill_dir: Path) -> bool:
    if not (skill_dir / "SKILL.md").exists():
        return False
    try:
        props = read_properties(skill_dir)
    except SkillError:
        return False
    return (props.metadata or {}).get("kind", "prompt") == "cli"


SKILL_NAMES = sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir() and _is_cli(p))


@pytest.fixture(params=[pytest.param(n, id=n) for n in SKILL_NAMES])
def skill(request: pytest.FixtureRequest, skill_loader: Callable[[str], ModuleType]) -> ModuleType:
    return skill_loader(request.param)


def test_u12_1_help(skill: ModuleType, runner: CliRunner) -> None:
    result = runner.invoke(skill.app, ["--help"])
    assert result.exit_code == 0


def test_u12_2_version(skill: ModuleType, runner: CliRunner) -> None:
    result = runner.invoke(skill.app, ["--version"])
    assert result.exit_code == 0
    assert skill.__version__ in result.output


def _skill_md_version(skill_dir: Path) -> str:
    text = (skill_dir / "SKILL.md").read_text()
    m = re.search(r'version:\s*"(.+?)"', text)
    return m.group(1) if m else ""


def test_u12_3_version_consistent(skill: ModuleType) -> None:
    skill_dir = SKILLS_DIR / skill.__name__
    py_version = skill.__version__
    md_version = _skill_md_version(skill_dir)
    pkg_version = json.loads((skill_dir / "package.json").read_text())["version"]
    assert py_version == md_version, f"__version__ ({py_version}) != SKILL.md ({md_version})"
    assert py_version == pkg_version, f"__version__ ({py_version}) != package.json ({pkg_version})"
