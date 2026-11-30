from importlib import import_module

from click.testing import CliRunner
from pytest import MonkeyPatch

from pymetrica.metric_calculators.architecture_stats.architecture_stats_calculator import (
    ArchitectureStatsCalculator,
    create_graph,
)
from pymetrica.metric_calculators.architecture_stats.get_architecture_stats import (
    architecture_stats,
)
from pymetrica.models import Codebase

calculator_module = import_module(
    "pymetrica.metric_calculators.architecture_stats.architecture_stats_calculator",
)


def test_calculates_instability_from_resolved_layer_dependencies(
    big_codebase: Codebase,
) -> None:
    metric = ArchitectureStatsCalculator().calculate_metric(big_codebase)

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
    metric = ArchitectureStatsCalculator().calculate_metric(big_codebase)

    assert metric.results.layers["exception_handlers"].size_klloc == 0.004
    assert metric.results.layers["middlewares"].size_klloc == 0.013
    assert metric.results.layers["routes"].size_klloc == 0.005
    assert metric.results.layers["root"].size_klloc == 0.011
    assert metric.results.layers["root"].dependencies == [
        "exception_handlers",
        "middlewares",
        "routes",
    ]


def test_omits_layers_without_graph_nodes(big_codebase: Codebase) -> None:
    big_codebase.layers["playground"] = []

    metric = ArchitectureStatsCalculator().calculate_metric(big_codebase)

    assert "playground" not in metric.results.layers


def test_formats_results_through_the_metric_summary(
    big_codebase: Codebase,
) -> None:
    metric = ArchitectureStatsCalculator().calculate_metric(big_codebase)

    assert "\nArchitecture Stats:\n" in metric.summary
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

    def tracked_create_graph(codebase: Codebase):
        nonlocal graph_creation_count
        graph_creation_count += 1
        return create_graph(codebase)

    monkeypatch.setattr(calculator_module, "create_graph", tracked_create_graph)

    analysis = ArchitectureStatsCalculator().analyze(
        big_codebase,
        generate_diagram=True,
        max_container_levels=2,
        group_deps_to_container=True,
    )

    assert graph_creation_count == 1
    assert analysis.architecture is not None
    assert analysis.diagram is not None
    assert "flowchart TB" in analysis.diagram
    assert analysis.metric.results.layers["root"].instability == 1.0


def test_command_uses_the_standard_metric_report() -> None:
    result = CliRunner().invoke(
        architecture_stats,
        ["./tests/sample_codebases/big_codebase"],
    )

    assert result.exit_code == 0
    assert "Metric: Architecture Stats" in result.output
    assert "Description: Architecture Stats summarizes" in result.output
    assert "root layer:" in result.output
    assert "dependencies: exception_handlers, middlewares, routes" in result.output
