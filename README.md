# Pymetrica

[![Tests Status](https://img.shields.io/github/actions/workflow/status/JuanJFarina/pymetrica/build.yml?branch=main)](https://github.com/JuanJFarina/pymetrica/actions)
[![PyPI version](https://img.shields.io/pypi/v/pymetrica)](https://pypi.org/project/pymetrica/)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org)

[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen)](https://github.com/pre-commit/pre-commit)
[![Dependabot](https://img.shields.io/badge/dependabot-enabled-brightgreen)](https://github.com/JuanJFarina/pymetrica/blob/main/.github/dependabot.yml)
[![Ruff](https://img.shields.io/badge/lint-ruff-ccff00)](https://github.com/astral-sh/ruff)
[![Pylint](https://img.shields.io/badge/lint-pylint-yellowgreen)](https://pylint.pycqa.org/)
[![Type Checked](https://img.shields.io/badge/type%20checked-mypy-blue)](http://mypy-lang.org/)

[![GitHub stars](https://img.shields.io/github/stars/JuanJFarina/pymetrica)](https://github.com/JuanJFarina/pymetrica/stargazers)
[![Downloads](https://img.shields.io/pypi/dm/pymetrica)](https://pypi.org/project/pymetrica/)
[![License](https://img.shields.io/github/license/JuanJFarina/pymetrica)](https://github.com/JuanJFarina/pymetrica/blob/main/LICENSE)

**Pymetrica** is a static analysis tool that computes **software engineering metrics for Python codebases**.

It parses Python source code using the **AST (Abstract Syntax Tree)** and
evaluates classical metrics used to assess **complexity, maintainability, and
architectural stability**.

The tool provides a modular architecture, a CLI interface, a reusable Python
API, and extensible reporting to help developers understand the structural
quality of their Python projects.

Repository:
[https://github.com/JuanJFarina/pymetrica](https://github.com/JuanJFarina/pymetrica)

---

# Example

Analyze a Python project:

```bash
pymetrica run-all path/to/project
```

By default, `run-all` emits a short terminal report. Use `--long-report`
when you want descriptive summaries and per-layer breakdowns. Use
`-rt BASIC_HOOK` when you want thresholds to produce a non-zero exit status
for CI or pre-commit.

Example short report (abridged):

```
----------------------------------------------------------------------------------------------------
Short Report
----------------------------------------------------------------------------------------------------
Metric: Base Stats
root_folder_path: /path/to/project
root_folder_name: project
folders_number: 0
files_number: 1
lloc_number: 40
estimated_k_tokens: 0
...
----------------------------------------------------------------------------------------------------
Metric: Abstract Lines Of Code
aloc_number: 6
aloc_percentage: 15.0
----------------------------------------------------------------------------------------------------
Metric: Cyclomatic Complexity
cc_number: 23
lloc_per_cc: 1.7391304347826086
----------------------------------------------------------------------------------------------------
Metric: Halstead Volume
hv_number: 704.5342159112735
hv_per_lloc: 17.613355397781838
----------------------------------------------------------------------------------------------------
Metric: Primitive Obsession
all_primitives_percent: 0.0
targeted_primitives_percent: 0.0
----------------------------------------------------------------------------------------------------
Metric: Maintainability Cost
maintainability_cost: 50.678396768622775
raw_line_cost: 50.638396768622776
----------------------------------------------------------------------------------------------------
Metric: Architecture Health
root:
  size_klloc: 0.04
  instability: 1.0
  dependencies: [services, utils]
----------------------------------------------------------------------------------------------------
```

Pymetrica can also analyze **architecture layers and dependencies** within the codebase.

If you switch to a single-metric command such as `pymetrica cc path/to/project`,
Pymetrica always prints the descriptive report format instead of this short
layout.

---

# Contents

* Features
* Why Pymetrica
* Metrics
* Installation
* Quick Start
* CLI Commands
* Configuration and Hooks
* Architecture Overview
* Python API
* Architecture Diagram Generation
* Testing
* Contributing
* License

---

# Features

* Static analysis of Python projects using the AST
* Logical Lines of Code (LLOC) analysis
* Comment density statistics
* Layered architecture detection based on directories
* Multiple classical software engineering metrics
* CLI interface for fast inspection of codebases
* Optional Mermaid architecture diagrams for top-level layers and components
* Configurable thresholds and file exclusion patterns from `pyproject.toml`
* Published `pre-commit` hooks for automated metric checks
* Reusable Python API for parser, calculators, and report generation
* Extensible metric and reporting system

---

# Why Pymetrica?

Several tools compute Python complexity metrics (such as **radon**, **lizard**, or **SonarQube integrations**). Pymetrica focuses on a different goal: **architecture-aware metric analysis**.

Unlike many static analysis tools, Pymetrica:

* groups metrics by **codebase layers** derived from directory structure
* computes **cross-layer coupling and instability metrics**
* produces **architecture diagrams** alongside metric results
* provides a modular framework for implementing new metrics

This makes it useful not only for measuring complexity, but also for analyzing **architectural quality** in Python projects.

---

# Metrics

`run-all` reports parser-level Base Stats followed by six software engineering
metrics.

## Base Stats

Summarizes the resolved analysis root, folder and file counts, logical lines of
code, comments, classes, functions, and estimated whole thousands of tokens.
The estimate divides each Python file's source-character count by
`characters_per_estimated_token` (default `4`), sums the results, and truncates
to whole thousands. Base Stats is informational and never contributes to a
threshold exit status.

---

## Abstract Lines of Code (ALOC)

Measures the amount of **abstraction and indirection** in the codebase by counting abstract constructs such as definitions and structural components.

High ALOC ratios may indicate excessive abstraction or over-engineering.

---

## Cyclomatic Complexity (CC)

Measures the **number of independent execution paths** in a program.

Calculated by analyzing control flow structures including:

* conditionals
* loops
* exception handling
* boolean logic
* comprehensions, assertions, context managers, and structural pattern matching

Higher values correspond to more complex and harder-to-maintain code.

---

## Halstead Volume (HV)

Measures implementation complexity based on **operators and operands** used in the program.

Derived from:

* program vocabulary
* program length
* token frequency

The current visitor counts Python AST operators such as assignments,
arithmetic and boolean operations, comparisons, control-flow keywords,
function and class definitions, and operands such as names, attributes, and
constants.

---

## Primitive Obsession (PO)

Highlights type annotations that rely heavily on primitive types instead of
domain-specific abstractions.

The current implementation counts primitive scalar annotations such as `int`,
`float`, `bool`, `str`, and `Any`, plus targeted container annotations such as
`dict`, `list`, `tuple`, and `set`. `Any` is also treated as targeted.
PEP 604 `|` unions are counted when every member resolves to one of the
supported primitive or container forms. Unsupported or custom annotation forms
are ignored rather than reported as primitive usage.

---

## Maintainability Cost (MC)

A composite metric derived from:

* Cyclomatic Complexity
* Halstead Volume
* Logical Lines of Code

It estimates the **expected maintenance effort** required for the codebase.
The score combines Halstead density, CC density, and a small LLOC-based size
penalty.

Lower scores indicate better maintainability.

---

## Architecture Health

Reports each layer's size, outgoing dependencies, and architectural instability
from Pymetrica's resolved internal dependency graph.

Instability is defined as:

```
Instability = Efferent Coupling / (Afferent Coupling + Efferent Coupling)
```

Values range from:

* **0 → Stable**
* **1 → Unstable**

---

# Installation

Requires **Python 3.10 or newer**.

Install the latest published package from PyPI:

```bash
pip install pymetrica
```

Or install from source:

```bash
git clone https://github.com/JuanJFarina/pymetrica
cd pymetrica
pip install -e .
```

After installation the CLI command becomes available:

```
pymetrica
```

---

# Quick Start

Analyze a Python project:

```bash
pymetrica run-all path/to/project
```

All analysis commands default to the current directory, so this is also valid:

```bash
pymetrica run-all
```

Configured `[tool.pymetrica].exclude` patterns are applied before the codebase
is parsed. To enforce thresholds in automation, use the hook report backend:

```bash
pymetrica run-all -rt BASIC_HOOK path/to/project
```

For an initial overview of a codebase:

```bash
pymetrica base-stats
```

To focus on one metric, run its dedicated command:

```bash
pymetrica cc path/to/project
```

Single-metric commands always use the descriptive report format.

---

# CLI Commands

```
pymetrica status
pymetrica base-stats
pymetrica aloc
pymetrica cc
pymetrica hv
pymetrica po
pymetrica mc
pymetrica architecture-health
pymetrica run-all
```

Typical usage pattern:

```
pymetrica <command> [DIR_PATH]
```

Notes:

* `DIR_PATH` defaults to the current directory
* `run-all` supports `--long-report` for descriptive summaries and per-layer detail
* `aloc`, `cc`, `hv`, `po`, `mc`, and `architecture-health` always emit the descriptive report format
* all parsing commands honor `[tool.pymetrica].exclude` patterns

---

# Configuration and Hooks

Pymetrica reads optional thresholds and exclusion patterns from
`[tool.pymetrica]` in `pyproject.toml`:

```toml
[tool.pymetrica]
aloc_fail_threshold = 30
cc_fail_threshold = 10
hv_fail_threshold = 30
po_all_fail_threshold = 10
po_targeted_fail_threshold = 2
mc_fail_threshold = 25
exclude = ["generated/*", "vendor/*"]
top_findings = 5

[tool.pymetrica.allowed_layer_dependencies]
api = ["services", "utils"]
services = ["repositories", "models"]
```

For CLI commands, configuration discovery starts at `DIR_PATH` and walks toward
the Git repository root. The nearest `pyproject.toml` containing
`[tool.pymetrica]` wins. This allows packages inside a monorepo to define their
own settings. Without a `.git` marker, the search can continue to the filesystem
root.

Built-in threshold defaults are active: `30` for ALOC, `7` for CC, `30` for
HV, `10` for all primitives, `2` for targeted primitives, and `25` for MC.
Set a threshold to `0` to disable failure gating for that metric. `exclude`
defaults to an empty list, `top_findings` defaults to `5`, and
`characters_per_estimated_token` defaults to `4`.

Important details:

* exclusions are matched against paths relative to the resolved analysis root
* matching uses Python's `fnmatch`
* exclusions skip matching Python files during parsing; layer discovery and
  folder counts can still include excluded directories
* thresholds are enforced by the `BASIC_HOOK` report backend; `BASIC_TERMINAL`
  prints values and exits with `0`
* `cc_fail_threshold` fails when `lloc_per_cc` falls below the configured value
* `run-all` combines threshold failures with exit-code weights `1` for ALOC,
  `2` for CC, `4` for HV, `8` for MC, `16` for PO, and `32` for Architecture
  Health dependency violations
* `allowed_layer_dependencies` is an allowlist; omitted layers are unrestricted,
  while an empty list permits no outgoing layer dependencies
* single-metric commands using `BASIC_HOOK` return their metric-specific exit
  code when the threshold fails
* `top_findings = 0` disables top-finding lists in failure messages

Pymetrica also publishes `pre-commit` hooks:

```yaml
repos:
  - repo: https://github.com/JuanJFarina/pymetrica
    rev: v1.7.0
    hooks:
      - id: pymetrica
      - id: pymetrica-mc
      - id: pymetrica-po
```

Available hook IDs today:

* `pymetrica`
* `pymetrica-aloc`
* `pymetrica-cc`
* `pymetrica-hv`
* `pymetrica-po`
* `pymetrica-mc`

---

# Architecture Overview

Pymetrica is built around a modular analysis pipeline.

```
Codebase Parsing
        ↓
Code Representation
        ↓
Metric Calculators
        ↓
Results
        ↓
Report Generators
```

Core components include:

### Parser

Recursively scans `.py` files and builds a structured representation of the codebase.

Extracted information includes:

* logical lines of code
* comment lines
* classes and functions
* directory structure

Files containing syntax errors are automatically skipped.

---

### Data Models

Core data structures are implemented using **Pydantic** models.

Main models include:

* `Code` – representation of a Python file
* `Codebase` – full project structure
* `Metric` – container for metric metadata and results
* `Results` – structured metric outputs

---

### Metric Calculators

Each metric is implemented as a subclass of an abstract `MetricCalculator`.

This design makes it easy to extend the system with additional metrics.

---

### Reporting

Metrics are rendered through pluggable report generators.

Currently supported:

* `BASIC_TERMINAL` terminal reports, with short and detailed layouts and a
  zero exit status
* `BASIC_HOOK` hook-oriented reports that show only failed metrics and return
  threshold-based exit statuses
* `JSON` machine-readable reports that expose threshold status while retaining
  a zero process exit status

Future formats may include Markdown or file-based outputs.

---

# Python API

The CLI and the Python API share the same parser, calculators, and report
registry. A typical programmatic workflow is:

```python
from pymetrica.codebase_parser import parse_codebase
from pymetrica.metric_calculators import (
    AlocCalculator,
    ArchitectureHealthCalculator,
    BaseStatsCalculator,
    CCCalculator,
    HalsteadVolumeCalculator,
    MaintainabilityCostCalculator,
    PrimitiveObsessionCalculator,
)
from pymetrica.report_generators import REPORTS_MAPPING
from pymetrica.utils.settings import update_config_from_pyproject

project_path = "path/to/project"
update_config_from_pyproject(project_path)
codebase = parse_codebase(project_path)

metrics = [
    BaseStatsCalculator().calculate_metric(codebase),
    AlocCalculator().calculate_metric(codebase),
    CCCalculator().calculate_metric(codebase),
    HalsteadVolumeCalculator().calculate_metric(codebase),
    PrimitiveObsessionCalculator().calculate_metric(codebase),
    MaintainabilityCostCalculator().calculate_metric(codebase),
    ArchitectureHealthCalculator().calculate_metric(codebase),
]

report_generator = REPORTS_MAPPING["BASIC_TERMINAL"](metrics)
print(report_generator.long_report().content)

ArchitectureHealthCalculator().analyze(
    codebase,
    generate_diagram=True,
    diagram_filename="architecture.mmd",
)
```

The CLI loads project configuration automatically. Library callers should call
`update_config_from_pyproject()` before `parse_codebase()` when they want the
target project's thresholds and exclusion patterns.

---

# Architecture Diagram Generation

Pymetrica can generate **Mermaid diagrams** from the resolved Architecture
Health dependency graph:

```
pymetrica architecture-health path/to/project --diagram
```

`architecture-health --diagram` writes
`<root>_YYYYMMDD_HH_MM.mmd` in the current working directory. Use
`--diagram-filename`, `--max-container-levels`, and
`--group-deps-to-container` to customize its output. An explicit filename is
normalized to `.mmd` and overwritten if it already exists. Relative paths are
resolved from the current working directory, and missing parent directories are
created automatically.

The generated `.mmd` files can be rendered using:

* Mermaid Live Editor
* VSCode Mermaid extensions
* documentation pipelines

The diagram uses the resolved module graph and supports nested containers.
This repository keeps automatically refreshed layer, high-level, and low-level
views under `architecture_diagrams/`.

---

# Testing

Tests are implemented using **pytest** and cover the parser, core metric
calculators, diagram generation, and bundled sample codebases.

Run tests with:

```
pytest
```

---

# Contributing

Contributions are welcome.

If you want to:

* implement a new metric
* improve the parser
* extend reporting capabilities

feel free to open an issue or submit a pull request.

---

# License

MIT License.
