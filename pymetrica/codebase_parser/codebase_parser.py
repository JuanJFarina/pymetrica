import ast
import os
from fnmatch import fnmatch
from pathlib import Path

from pymetrica.models import Code, Codebase
from pymetrica.utils import is_comment_line, is_logical_line_of_code, log
from pymetrica.utils.settings import Config


def parse_codebase(dir_path: str) -> Codebase:  # pylint: disable=too-many-locals
    base = get_base_path(dir_path)
    total_lloc = 0
    total_comments = 0
    total_classes_definitions = 0
    total_functions_definitions = 0
    layers = get_layers_from_path(base)
    root_files = list[Code]()

    for path in base.rglob("*.py"):
        if is_excluded(path, base):
            log.info(
                f"parse_codebase.{path = } excluded by pyproject.toml configuration",
            )
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            log.debug(f"parse_codebase.UnicodeDecodeError.{path = }")
            log.debug(f"parse_codebase.UnicodeDecodeError: {e = }")
            continue
        lines = source.splitlines(keepends=True)
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            log.debug(f"parse_codebase.SyntaxError.{path = }")
            log.debug(f"parse_codebase.SyntaxError: {e = }")
            continue
        total_classes_definitions += sum(
            isinstance(n, ast.ClassDef) for n in ast.walk(tree)
        )
        total_functions_definitions += sum(
            isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            for n in ast.walk(tree)
        )

        total_lloc += (
            file_lloc := sum(1 for line in lines if is_logical_line_of_code(line))
        )
        total_comments += (
            file_comments := sum(1 for line in lines if is_comment_line(line))
        )
        list_reference = None
        for layer in layers:
            if str(path).startswith(layer):
                list_reference = layers[layer]
                break
        if list_reference is None:
            list_reference = root_files
        module = Code(
            filepath=str(path),
            filename=path.name,
            lloc_number=file_lloc,
            comments_number=file_comments,
            code_lines=lines,
            code=source,
        )
        log.debug(f"parse_codebase.{module.filepath = }")
        list_reference.append(module)

    total_files = sum(len(files) for files in layers.values()) + len(root_files)

    return Codebase(
        root_folder_path=str(base),
        root_folder_name=os.path.basename(str(base)),
        folders_number=sum(1 for p in base.rglob("*") if p.is_dir()),
        files_number=total_files,
        lloc_number=total_lloc,
        lloc_file_ratio=(
            f"{total_lloc / (total_files or 1):.1f}:{1 if total_files else 0}"
        ),
        comments_number=total_comments,
        comment_lloc_ratio=(
            f"{1 if total_comments else 0}:{total_lloc / (total_comments or 1):.1f}"
        ),
        classes_number=total_classes_definitions,
        functions_number=total_functions_definitions,
        layers=layers,
        root_files=root_files,
        estimated_k_tokens=int(
            sum(
                code.estimated_token_count
                for code in root_files
                + [file for layer in layers.values() for file in layer]
            )
            / 1000
        ),
    )


def is_excluded(path: Path, root: Path) -> bool:
    rel_path = path.relative_to(root).as_posix()
    return any(fnmatch(rel_path, p) for p in Config.exclude)


def get_base_path(dir_path: str) -> Path:
    base = Path(dir_path).absolute()
    if dir_path == ".":
        log.info(
            f"parse_codebase.{dir_path = }, which resolves to {base}",
        )
        src_folder = Path(str(base) + os.sep + "src")
        app_folder = Path(str(base) + os.sep + "app")
        root_folder = (str(base).rsplit(os.sep, maxsplit=1)[-1]).replace("-", "_")
        with_underscores_folder = Path(str(base) + os.sep + root_folder)
        base = check_possible_bases(
            base,
            [src_folder, app_folder, with_underscores_folder],
        )
    return base


def check_possible_bases(base: Path, folders: list[Path]) -> Path:
    for folder in folders:
        if folder.exists() and folder.is_dir():
            log.info(
                f"parse_codebase: {folder} exists and is a directory, "
                f"using it as base path instead of {base}",
            )
            base = folder
    return base


def get_layers_from_path(base: Path) -> dict[str, list[Code]]:
    return {
        str(dir): list[Code]()
        for dir in base.iterdir()
        if dir.is_dir() and dir.name != "__pycache__"
    }
