from pathlib import Path

import pytest
from pytest import MonkeyPatch

from pymetrica.codebase_parser.codebase_parser import parse_codebase
from pymetrica.models.codebase import Codebase
from pymetrica.utils.settings import Config


def test_parse_codebase(
    small_codebase_path: str,
    expected_small_codebase: Codebase,
) -> None:
    codebase = parse_codebase(small_codebase_path)
    assert codebase.root_folder_name == expected_small_codebase.root_folder_name
    assert codebase.folders_number == expected_small_codebase.folders_number
    assert codebase.files_number == expected_small_codebase.files_number
    assert codebase.lloc_number == expected_small_codebase.lloc_number
    assert codebase.lloc_file_ratio == expected_small_codebase.lloc_file_ratio
    assert codebase.comments_number == expected_small_codebase.comments_number
    assert codebase.comment_lloc_ratio == expected_small_codebase.comment_lloc_ratio
    assert codebase.classes_number == expected_small_codebase.classes_number
    assert codebase.functions_number == expected_small_codebase.functions_number

    assert len(codebase.layers) == 0
    assert len(codebase.files) == 1


def test_parse_big_codebase(
    big_codebase_path: str,
    expected_big_codebase: Codebase,
) -> None:
    codebase = parse_codebase(big_codebase_path)
    assert codebase.root_folder_name == expected_big_codebase.root_folder_name
    assert codebase.folders_number == expected_big_codebase.folders_number
    assert codebase.files_number == expected_big_codebase.files_number
    assert codebase.lloc_number == expected_big_codebase.lloc_number
    assert codebase.lloc_file_ratio == expected_big_codebase.lloc_file_ratio
    assert codebase.comments_number == expected_big_codebase.comments_number
    assert codebase.comment_lloc_ratio == expected_big_codebase.comment_lloc_ratio
    assert codebase.classes_number == expected_big_codebase.classes_number
    assert codebase.functions_number == expected_big_codebase.functions_number

    assert len(codebase.layers) == 3
    assert len(codebase.files) == 8


def test_parse_codebase_skips_excluded_files(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    (tmp_path / "generated").mkdir()
    (tmp_path / "generated" / "models.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "keep.py").write_text("y = 2\n", encoding="utf-8")
    monkeypatch.setattr(Config, "exclude", ["generated/*"])

    codebase = parse_codebase(str(tmp_path))

    assert [code.filename for code in codebase.files] == ["keep.py"]
    assert codebase.files_number == 1
    assert codebase.lloc_number == 1


# At 4 characters per token: 999, 1000 and 1999 estimated tokens.
@pytest.mark.parametrize(
    ("characters", "expected_k_tokens"),
    [(3996, 0), (4000, 1), (7996, 1)],
)
def test_estimated_k_tokens_truncates_to_whole_thousands(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
    characters: int,
    expected_k_tokens: int,
) -> None:
    monkeypatch.setattr(Config, "characters_per_estimated_token", 4)
    (tmp_path / "module.py").write_text("#" * characters, encoding="utf-8")

    codebase = parse_codebase(str(tmp_path))

    assert codebase.estimated_k_tokens == expected_k_tokens


def test_dot_path_resolves_to_src_folder(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert parse_codebase(".").root_folder_name == "src"


def test_explicit_path_is_analyzed_as_given(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("x = 1\n", encoding="utf-8")

    assert parse_codebase(str(tmp_path)).root_folder_name == tmp_path.name


def test_dot_path_resolves_to_package_with_hyphens_as_underscores(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    project = tmp_path / "my-project"
    (project / "my_project").mkdir(parents=True)
    (project / "my_project" / "module.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.chdir(project)

    assert parse_codebase(".").root_folder_name == "my_project"


def test_dot_path_ignores_candidate_that_is_not_a_directory(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    (tmp_path / "src").write_text("not a directory\n", encoding="utf-8")
    (tmp_path / "module.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    codebase = parse_codebase(".")

    assert codebase.root_folder_name == tmp_path.name
    assert codebase.files_number == 1
