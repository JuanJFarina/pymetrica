import click

from pymetrica.codebase_parser import parse_codebase
from pymetrica.report_generators import REPORTS_MAPPING
from pymetrica.utils import run_profiler
from pymetrica.utils.settings import update_config_from_pyproject

from .base_stats_calculator import BaseStatsCalculator

base_stats_calculator = BaseStatsCalculator()


@click.command()
@click.argument("dir_path", default=".")
@run_profiler
def base_stats(dir_path: str) -> None:
    update_config_from_pyproject(dir_path)
    codebase = parse_codebase(dir_path)

    metric = base_stats_calculator.calculate_metric(codebase)
    report = REPORTS_MAPPING["BASIC_TERMINAL"]([metric]).long_report()
    report.echo_and_exit()
