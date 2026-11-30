import click

from pymetrica.codebase_parser import parse_codebase
from pymetrica.report_generators import REPORTS_MAPPING
from pymetrica.utils import run_profiler
from pymetrica.utils.settings import update_config_from_pyproject

from .architecture_stats_calculator import ArchitectureStatsCalculator

architecture_stats_calculator = ArchitectureStatsCalculator()


@click.command()
@click.option("-rt", "--report-type", type=str, default="BASIC_TERMINAL")
@click.option(
    "--diagram",
    is_flag=True,
    help="Whether to generate a diagram of the codebase structure.",
)
@click.argument("dir_path", default=".")
@click.argument("max_container_levels", default=1)
@click.argument("group_deps_to_container", default=False)
@click.argument("diagram_filename", required=False)
@run_profiler
def architecture_stats(
    dir_path: str,
    diagram: bool = False,
    max_container_levels: int = 1,
    group_deps_to_container: bool = False,
    diagram_filename: str | None = None,
    report_type: str = "BASIC_TERMINAL",
) -> None:
    update_config_from_pyproject(dir_path)
    codebase = parse_codebase(dir_path)
    analysis = architecture_stats_calculator.analyze(
        codebase,
        generate_diagram=diagram,
        max_container_levels=max_container_levels,
        group_deps_to_container=group_deps_to_container,
        diagram_filename=diagram_filename,
    )
    if diagram and diagram_filename is None and analysis.diagram is not None:
        click.echo(analysis.diagram)

    report_generator = REPORTS_MAPPING[report_type]([analysis.metric])
    report = report_generator.long_report()
    report.echo_and_exit()
