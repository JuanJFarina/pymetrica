# Getting Started

## Installation

Install the latest published package from PyPI:

```bash
pip install pymetrica
```

Or install the project from source:

```bash
git clone https://github.com/JuanJFarina/pymetrica.git
cd pymetrica
pip install -e .
```

Pymetrica requires Python 3.10 or newer.

## Confirm the CLI Is Available

```bash
pymetrica status
```

Expected output:

```text
Pymetrica health check passed. All systems operational.
```

## Run Your First Analysis

Analyze a Python project with the full metrics pipeline:

```bash
pymetrica run-all path/to/project
```

Omit the path to analyze the current directory:

```bash
pymetrica run-all
```

The default output is a short terminal report with the top-level values for
Base Stats and every code-quality metric. Use `--long-report` when you want the
descriptive summaries and per-layer breakdown.

Thresholds are enforced when you use the hook report backend:

```bash
pymetrica run-all -rt BASIC_HOOK path/to/project
```

You can combine it with `--long-report` if you want the longer failure output.
Any configured `[tool.pymetrica].exclude` patterns are applied before the
codebase is parsed.

### Example Short Report Excerpt

This abridged excerpt comes from running `pymetrica run-all` against the bundled
sample codebase under `tests/sample_codebases/small_codebase`:

```text
----------------------------------------------------------------------------------------------------
Short Report
----------------------------------------------------------------------------------------------------
Metric: Base Stats
root_folder_path: /path/to/small_codebase
root_folder_name: small_codebase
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

If you switch to a single-metric command such as `pymetrica cc path/to/project`,
Pymetrica always prints the descriptive report format instead of this short
compact layout.

## Inspect Base Stats

If you want a parser-level overview before running the full metrics set, start
with `base-stats`:

```bash
pymetrica base-stats
```

Pass an explicit path when you want to inspect another project.

## Generate an Architecture Health Diagram

Use the resolved dependency graph when you need container depth and dependency
grouping:

```bash
pymetrica architecture-health path/to/project --diagram
```

This writes `<root>_YYYYMMDD_HH_MM.mmd` in the current working directory.
`--diagram-filename PATH` enables generation by itself, normalizes `PATH` to a
`.mmd` suffix, creates missing parent directories, and overwrites an existing
file. Relative paths start from the current working directory. Use
`--max-container-levels INTEGER` and `--group-deps-to-container` to control the
diagram structure.

## Understand the Main Output Areas

`run-all` exposes Base Stats and six code-quality metrics:

- `Base Stats` for parser-level structure, source counts, and estimated token
  size in whole thousands.
- `ALOC` for abstraction-heavy lines and unused concrete class bodies.
- `CC` for cyclomatic complexity.
- `HV` for Halstead volume.
- `PO` for primitive obsession in type annotations.
- `MC` for maintainability cost.
- `Architecture Health` for layer size, coupling, instability, and dependencies.

Base Stats is informational. Architecture Health contributes exit code `32`
when a configured layer dependency allowlist is violated.

See [Metrics](metrics.md) for the full definitions and reporting details.

## Where to Go Next

- [CLI Reference](cli.md) documents every public command and option.
- [Configuration](configuration.md) covers thresholds, exclusions, hooks, exit
  codes, and CI use.
- [Architecture](architecture.md) explains layer detection and diagram output.
- [API Reference](api.md) covers the exported Python modules.
