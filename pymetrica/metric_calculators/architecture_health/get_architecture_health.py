from datetime import datetime
from pathlib import Path

import click

# The Click callback receives one parameter for each user-facing option.
# pylint: disable=too-many-arguments,too-many-positional-arguments
from pymetrica.codebase_parser import parse_codebase
from pymetrica.report_generators import REPORTS_MAPPING
from pymetrica.utils import run_profiler
from pymetrica.utils.settings import update_config_from_pyproject

from .architecture_health_calculator import ArchitectureHealthCalculator

architecture_health_calculator = ArchitectureHealthCalculator()


def _diagram_output_filename(
    root_name: str,
    requested_filename: str | None,
) -> str:
    if requested_filename is not None:
        return str(Path(requested_filename).with_suffix(".mmd"))
    timestamp = datetime.now().strftime("%Y%m%d_%H_%M")
    return f"{root_name}_{timestamp}.mmd"


@click.command()
@click.option(
    "-a",
    "--audit",
    is_flag=True,
    help="Whether to fail if the architecture health is not met.",
)
@click.option(
    "-rt",
    "--report-type",
    type=click.Choice(REPORTS_MAPPING),
    default="BASIC_TERMINAL",
    show_default=True,
)
@click.option(
    "--diagram",
    is_flag=True,
    help="Whether to generate a diagram of the codebase structure.",
)
@click.option(
    "--diagram-filename",
    type=click.Path(dir_okay=False, path_type=str),
    help="Write the generated diagram to this .mmd file.",
)
@click.option(
    "--group-deps-to-container",
    is_flag=True,
    help="Group component dependencies by their target container.",
)
@click.option(
    "--max-container-levels",
    type=click.IntRange(min=1),
    default=1,
    show_default=True,
    help="Maximum number of container levels in the diagram.",
)
@click.argument("dir_path", default=".")
@run_profiler
def architecture_health(
    dir_path: str,
    diagram: bool = False,
    max_container_levels: int = 1,
    group_deps_to_container: bool = False,
    diagram_filename: str | None = None,
    report_type: str = "BASIC_TERMINAL",
    audit: bool = False,
) -> None:
    update_config_from_pyproject(dir_path)
    codebase = parse_codebase(dir_path)
    generate_diagram = diagram or diagram_filename is not None
    diagram_output_filename = (
        _diagram_output_filename(codebase.root_folder_name, diagram_filename)
        if generate_diagram
        else None
    )
    analysis = architecture_health_calculator.analyze(
        codebase,
        generate_diagram=generate_diagram,
        max_container_levels=max_container_levels,
        group_deps_to_container=group_deps_to_container,
        diagram_filename=diagram_output_filename,
    )

    report_generator = REPORTS_MAPPING[report_type]([analysis.metric])
    report = report_generator.long_report(audit)
    report.echo_and_exit()
