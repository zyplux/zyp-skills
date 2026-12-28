"""Tests for the suggest skill."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from toon_format import decode

if TYPE_CHECKING:
    from collections.abc import Callable

    from typer.testing import Result

SUGGESTION_COUNT = 2


def test_u11_1_saves_suggestion_file(invoke: Callable[..., Result], suggest_dir: Path) -> None:
    result = invoke("peek", "## Bug\n\nSomething broke")
    assert result.output.strip()
    files = list((suggest_dir / "peek").glob("suggestion_*.md"))
    assert len(files) == 1
    assert files[0].read_text() == "## Bug\n\nSomething broke\n"


def test_u11_2_output_is_toon(invoke: Callable[..., Result]) -> None:
    result = invoke("peek", "test text")
    parsed = decode(result.output.strip())
    assert isinstance(parsed, dict)
    assert "saved" in parsed
    assert Path(parsed["saved"]).exists()


def test_u11_3_creates_skill_subdirectory(invoke: Callable[..., Result], suggest_dir: Path) -> None:
    invoke("newskill", "some suggestion")
    assert (suggest_dir / "newskill").is_dir()


def test_u11_4_multiple_suggestions_unique_files(invoke: Callable[..., Result], suggest_dir: Path) -> None:
    invoke("peek", "first")
    invoke("peek", "second")
    files = sorted((suggest_dir / "peek").glob("suggestion_*.md"))
    assert len(files) == SUGGESTION_COUNT
    contents = {f.read_text() for f in files}
    assert "first\n" in contents
    assert "second\n" in contents


@pytest.mark.parametrize("skill", ["../outside", "a/../b", "..", ".", "sub/skill"])
def test_u11_5_skill_name_with_path_separators_errors(invoke: Callable[..., Result], skill: str) -> None:
    result = invoke(skill, "some suggestion", expect_error=True)
    assert result.exit_code != 0
    assert "invalid skill name" in result.output.lower()


def test_u11_6_missing_args_fails(invoke: Callable[..., Result]) -> None:
    result = invoke(expect_error=True)
    assert result.exit_code != 0


@pytest.mark.parametrize(
    ("args", "stdin"),
    [
        (["peek"], "from stdin\n"),
        (["peek", "-"], "piped content\n"),
    ],
    ids=["omitted", "dash"],
)
def test_u11_7_reads_stdin(invoke: Callable[..., Result], suggest_dir: Path, args: list[str], stdin: str) -> None:
    invoke(*args, stdin=stdin)
    files = list((suggest_dir / "peek").glob("suggestion_*.md"))
    assert len(files) == 1
    assert files[0].read_text() == stdin + "\n"


def test_u11_8_markdown_content_preserved(invoke: Callable[..., Result], suggest_dir: Path) -> None:
    md = "## Feature request\n\n- bullet one\n- bullet two\n\n```python\nprint('hello')\n```"
    invoke("peek", md)
    files = list((suggest_dir / "peek").glob("suggestion_*.md"))
    assert files[0].read_text() == md + "\n"


def test_u11_9_suggest_dir_from_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """SKILL_SUGGEST_DIR env var overrides the default directory."""
    custom = tmp_path / "custom-suggestions"
    monkeypatch.setenv("SKILL_SUGGEST_DIR", str(custom))
    spec = importlib.util.spec_from_file_location(
        "suggest_env",
        Path(__file__).resolve().parents[3] / "skills" / "suggest" / "suggest.py",
    )
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert custom == mod.SKILL_SUGGEST_DIR


def test_u11_10_suggest_dir_default_without_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without SKILL_SUGGEST_DIR env var, falls back to ~/Documents/skill-suggestions."""
    monkeypatch.delenv("SKILL_SUGGEST_DIR", raising=False)
    spec = importlib.util.spec_from_file_location(
        "suggest_default",
        Path(__file__).resolve().parents[3] / "skills" / "suggest" / "suggest.py",
    )
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert Path.home() / "Documents" / "skill-suggestions" == mod.SKILL_SUGGEST_DIR
