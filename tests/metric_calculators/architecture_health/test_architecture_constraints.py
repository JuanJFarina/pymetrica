from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

from pytest import MonkeyPatch

from pymetrica.metric_calculators.architecture_health import (
    ArchitectureHealthCalculator,
)
from pymetrica.models import Codebase
from pymetrica.report_generators import REPORTS_MAPPING
from pymetrica.utils.settings import Config, Configuration, update_config_from_pyproject

metric_module = import_module(
    "pymetrica.metric_calculators.architecture_health.architecture_health_metric",
)


def test_configuration_accepts_layer_dependency_constraints() -> None:
    configuration = Configuration(
        allowed_layer_dependencies={
            "api": ["services", "utils"],
        },
    )

    assert configuration.allowed_layer_dependencies == {
        "api": ["services", "utils"],
    }


def test_loads_allowed_layer_dependencies_from_pyproject(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pymetrica.allowed_layer_dependencies]\napi = ["services", "utils"]\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(Config, "allowed_layer_dependencies", {})

    update_config_from_pyproject(str(tmp_path))

    assert Config.allowed_layer_dependencies == {
        "api": ["services", "utils"],
    }


def test_passes_when_layer_dependencies_are_allowed(
    big_codebase: Codebase,
    monkeypatch: MonkeyPatch,
) -> None:
    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)
    monkeypatch.setattr(
        metric_module,
        "Config",
        SimpleNamespace(
            allowed_layer_dependencies={
                "root": ["exception_handlers", "middlewares", "routes"],
            },
        ),
        raising=False,
    )

    assert metric.exceeds_threshold() is False


def test_fails_with_exit_code_32_for_disallowed_dependencies(
    big_codebase: Codebase,
    monkeypatch: MonkeyPatch,
) -> None:
    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)
    monkeypatch.setattr(
        metric_module,
        "Config",
        SimpleNamespace(
            allowed_layer_dependencies={
                "root": ["routes"],
            },
        ),
        raising=False,
    )

    report = REPORTS_MAPPING["BASIC_HOOK"]([metric]).long_report()

    assert metric.exceeds_threshold() is True
    assert report.exit_status == 32
    assert "root" in report.content
    assert "exception_handlers, middlewares" in report.content
