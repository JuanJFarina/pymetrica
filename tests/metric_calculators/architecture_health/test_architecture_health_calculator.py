from datetime import datetime
from importlib import import_module
from pathlib import Path

from click.testing import CliRunner
from pytest import MonkeyPatch, approx

from pymetrica.metric_calculators.architecture_health.architecture_health_calculator import (
    ArchitectureHealthCalculator,
)
from pymetrica.metric_calculators.architecture_health.get_architecture_health import (
    architecture_health,
)
from pymetrica.metric_calculators.architecture_health.graph_builder import create_graph
from pymetrica.models import Codebase, Graph

calculator_module = import_module(
    "pymetrica.metric_calculators.architecture_health.architecture_health_calculator",
)


def test_calculates_instability_from_resolved_layer_dependencies(
    big_codebase: Codebase,
) -> None:
    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)

    instability = {
        layer: stats.instability for layer, stats in metric.results.layers.items()
    }

    assert instability == {
        "exception_handlers": 0.0,
        "middlewares": 0.0,
        "routes": 0.0,
        "root": 1.0,
    }


def test_reports_layer_size_and_outgoing_dependencies(
    big_codebase: Codebase,
) -> None:
    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)

    assert metric.results.layers["exception_handlers"].size_klloc == approx(0.004)
    assert metric.results.layers["middlewares"].size_klloc == approx(0.013)
    assert metric.results.layers["routes"].size_klloc == approx(0.005)
    assert metric.results.layers["root"].size_klloc == approx(0.011)
    assert metric.results.layers["root"].dependencies == [
        "exception_handlers",
        "middlewares",
        "routes",
    ]


def test_omits_layers_without_graph_nodes(big_codebase: Codebase) -> None:
    big_codebase.layers["playground"] = []

    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)

    assert "playground" not in metric.results.layers


def test_formats_results_through_the_metric_summary(
    big_codebase: Codebase,
) -> None:
    metric = ArchitectureHealthCalculator().calculate_metric(big_codebase)

    assert "\nArchitecture Health:\n" in metric.summary
    assert "  root layer:\n" in metric.summary
    assert "    size: 0.0 kLLOC\n" in metric.summary
    assert "    instability: " in metric.summary
    assert (
        "    dependencies: exception_handlers, middlewares, routes\n" in metric.summary
    )


def test_reuses_one_graph_for_stats_and_optional_diagram(
    big_codebase: Codebase,
    monkeypatch: MonkeyPatch,
) -> None:
    graph_creation_count = 0

    def tracked_create_graph(codebase: Codebase) -> Graph:
        nonlocal graph_creation_count
        graph_creation_count += 1
        return create_graph(codebase)

    monkeypatch.setattr(calculator_module, "create_graph", tracked_create_graph)

    analysis = ArchitectureHealthCalculator().analyze(
        big_codebase,
        generate_diagram=True,
        max_container_levels=2,
        group_deps_to_container=True,
    )

    assert graph_creation_count == 1
    assert analysis.architecture is not None
    assert analysis.diagram is not None
    assert "flowchart TB" in analysis.diagram
    assert analysis.metric.results.layers["root"].instability == approx(1.0)


def test_command_uses_the_standard_metric_report() -> None:
    result = CliRunner().invoke(
        architecture_health,
        ["./tests/sample_codebases/big_codebase"],
    )

    assert result.exit_code == 0
    assert "Metric: Architecture Health" in result.output
    assert "Description: Architecture Health summarizes" in result.output
    assert "root layer:" in result.output
    assert "dependencies: exception_handlers, middlewares, routes" in result.output


def test_diagram_filename_enables_diagram_generation(tmp_path: Path) -> None:
    diagram_path = tmp_path / "architecture.mmd"
    diagram_path.write_text("stale diagram", encoding="utf-8")

    result = CliRunner().invoke(
        architecture_health,
        [
            "./tests/sample_codebases/big_codebase",
            "--diagram-filename",
            str(diagram_path.with_suffix("")),
            "--max-container-levels",
            "2",
            "--group-deps-to-container",
        ],
    )

    assert result.exit_code == 0
    assert diagram_path.read_text(encoding="utf-8").startswith("%%{init:")


def test_diagram_uses_timestamped_root_name_by_default(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    codebase_path = Path("./tests/sample_codebases/big_codebase").resolve()
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(
        architecture_health,
        [str(codebase_path), "--diagram"],
    )

    generated_diagrams = list(tmp_path.glob("big_codebase_*.mmd"))
    assert result.exit_code == 0
    assert len(generated_diagrams) == 1
    timestamp = generated_diagrams[0].stem.removeprefix("big_codebase_")
    datetime.strptime(timestamp, "%Y%m%d_%H_%M")


def test_rejects_invalid_cli_choices() -> None:
    runner = CliRunner()

    invalid_depth = runner.invoke(
        architecture_health,
        ["--max-container-levels", "0"],
    )
    invalid_report = runner.invoke(
        architecture_health,
        ["--report-type", "UNKNOWN"],
    )

    assert invalid_depth.exit_code == 2
    assert invalid_report.exit_code == 2
