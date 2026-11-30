# Pymetrica

Pymetrica is a static analysis tool for Python codebases that combines
classical software metrics with architecture-aware reporting.

It parses source files with the Python AST, groups code by top-level layers,
and produces reports that help you reason about complexity, maintainability,
and coupling.

## What You Can Do

- Run Base Stats and all six code-quality metrics with `pymetrica run-all`.
- Inspect parser and codebase statistics with `pymetrica base-stats`.
- Generate Mermaid `.mmd` diagrams from the resolved dependency view with
  `architecture-health --diagram`.
- Fail CI with the `BASIC_HOOK` report backend and configurable thresholds from
  `pyproject.toml`.
- Produce machine-readable output with the `JSON` report backend.
- Reuse the parser and metric calculators directly from Python.
- Install bundled `pre-commit` hooks for automated metric checks.
- Drill into individual metrics such as ALOC, CC, HV, PO, MC, and Architecture Health.

## Quick Start

```bash
pip install pymetrica
pymetrica run-all
```

Analysis commands default to the current directory when no path is supplied.
Pymetrica requires Python 3.10 or newer.

## Read Next

- [Getting Started](usage.md) for installation, first commands, and example
  output.
- [CLI Reference](cli.md) for every public command and supported option.
- [Configuration](configuration.md) for thresholds, exclusions, hooks, exit
  codes, and CI usage.
- [Metrics](metrics.md) for metric definitions, output formats, and
  interpretation guidance.
- [Architecture](architecture.md) for parsing, layering, and diagram behavior.
- [API Reference](api.md) for the package's public Python surface and extension
  points.

## Source

The project source, issue tracker, and release history live in the
[GitHub repository](https://github.com/JuanJFarina/pymetrica).
