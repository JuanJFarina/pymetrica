# CLI Reference

Pymetrica installs the main `pymetrica` command-line entrypoint and a small set
of standalone helper scripts for common metric runs.

## Main Entrypoint

```bash
pymetrica [OPTIONS] COMMAND [ARGS]...
```

Available commands:

- `status`
- `run-all`
- `base-stats`
- `aloc`
- `cc`
- `hv`
- `po`
- `mc`
- `architecture-health`

## Shared Conventions

- `DIR_PATH` is the directory Pymetrica will analyze and defaults to `"."`.
- `-rt` / `--report-type` supports `BASIC_TERMINAL`, `BASIC_HOOK`, and `JSON`.
- All parsing commands honor `[tool.pymetrica].exclude` patterns discovered
  from `DIR_PATH`.
- `BASIC_TERMINAL` prints metric values and exits with `0`.
- `BASIC_HOOK` enforces thresholds and returns non-zero exit statuses when
  metrics fail.
- `JSON` returns machine-readable output and exits with `0`, while its
  `threshold_exit_status` field exposes the corresponding threshold status.
- Only `run-all` supports `--long-report`. Single-metric commands always print
  the descriptive report format.
- `architecture-health` reports layer size, instability, and dependencies. With
  `BASIC_HOOK`, configured dependency-allowlist violations fail with code `32`.
- `BASIC_HOOK` is intended for pre-commit hooks and reports only failed metrics.

### JSON Report Shape

The short JSON report contains a list of metric names and results:

```json
{
  "metrics": [
    {
      "name": "Cyclomatic Complexity",
      "results": {
        "cc_number": 23,
        "lloc_per_cc": 1.7391304347826086
      }
    }
  ],
  "threshold_exit_status": 2,
  "failures": "Cyclomatic Complexity threshold details..."
}
```

The long JSON report adds `description` and `summary` to every metric object.
`threshold_exit_status` contains the status that `BASIC_HOOK` would return, but
the JSON process itself exits with `0`. `failures` is a single human-readable
string and is empty when no threshold fails. Audit mode includes guidance in
that string without changing `threshold_exit_status`.

## `status`

Checks that the CLI is installed and runnable.

```bash
pymetrica status
```

Expected output:

```text
Pymetrica health check passed. All systems operational.
```

## `run-all`

Runs the full metrics pipeline across the target codebase.

```bash
pymetrica run-all [-a|--audit] [-lr|--long-report] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

What it does:

- Parses the codebase.
- Computes `Base Stats`, `ALOC`, `CC`, `HV`, `Primitive Obsession`,
  `Maintainability Cost`, and `Architecture Health`.
- Uses the longer descriptive layout when `--long-report` is set.
- Includes top findings regardless of threshold values when `--audit` is set.
- Returns a composite non-zero exit code if any configured thresholds fail when
  `-rt BASIC_HOOK` is used.

Examples:

```bash
pymetrica run-all
pymetrica run-all .
pymetrica run-all --long-report path/to/project
pymetrica run-all -rt BASIC_TERMINAL path/to/project
pymetrica run-all -rt JSON path/to/project
```

### `run-all` Exit Codes

These exit codes apply to `run-all` when `-rt BASIC_HOOK` is used. The default
`BASIC_TERMINAL` report backend exits with `0`.

Threshold failures are additive:

- `1`: ALOC threshold exceeded
- `2`: CC threshold failed
- `4`: HV threshold exceeded
- `8`: Maintainability Cost threshold exceeded
- `16`: Primitive Obsession threshold exceeded
- `32`: Architecture Health dependency allowlist violated

For example, an exit code of `5` means both the ALOC and HV thresholds were
exceeded. An exit code of `24` means Primitive Obsession and Maintainability
Cost failed. The maximum composite failure code is `63`.

## `base-stats`

Parses the target codebase and prints parser-level statistics.

```bash
pymetrica base-stats [--diagram] [DIR_PATH] [DIAGRAM_FILENAME]
```

The output includes:

- `root_folder_path`
- `root_folder_name`
- `folders_number`
- `files_number`
- `lloc_number`
- `lloc_file_ratio`
- `comments_number`
- `comment_lloc_ratio`
- `classes_number`
- `functions_number`
- `estimated_token_count`

Base Stats always uses the descriptive terminal report and never contributes to
a threshold exit status.

Examples:

```bash
pymetrica base-stats
pymetrica base-stats .
pymetrica base-stats --diagram .
pymetrica base-stats --diagram path/to/project architecture.mmd
```

When `--diagram` is enabled without `DIAGRAM_FILENAME`, Pymetrica writes a file
named `architecture_diagram_<UTC timestamp>.mmd`. Supply `DIR_PATH` before
`DIAGRAM_FILENAME` when choosing a filename.

## Single-Metric Commands

Use these commands when you want one metric at a time instead of the full
pipeline.

These commands always emit the descriptive report format. There is no
single-metric equivalent of `run-all --long-report`.

### `aloc`

```bash
pymetrica aloc [-a|--audit] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

Reports the `Abstract Lines Of Code` metric. With `BASIC_HOOK`, exits with `1`
when `aloc_fail_threshold` is positive and exceeded.

### `cc`

```bash
pymetrica cc [-a|--audit] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

Reports `Cyclomatic Complexity`. With `BASIC_HOOK`, exits with `2` when
`cc_fail_threshold` is positive and `lloc_per_cc` falls below it.

### `hv`

```bash
pymetrica hv [-a|--audit] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

Reports `Halstead Volume`. With `BASIC_HOOK`, exits with `4` when
`hv_fail_threshold` is positive and exceeded.

### `po`

```bash
pymetrica po [-a|--audit] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

Reports `Primitive Obsession`. With `BASIC_HOOK`, exits with `16` when either
`po_all_fail_threshold` or `po_targeted_fail_threshold` is positive and
exceeded.

### `mc`

```bash
pymetrica mc [-a|--audit] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON] [DIR_PATH]
```

Reports `Maintainability Cost`. With `BASIC_HOOK`, exits with `8` when
`mc_fail_threshold` is positive and exceeded.

### `architecture-health`

```bash
pymetrica architecture-health [DIR_PATH] [--diagram] [--diagram-filename PATH] [--max-container-levels INTEGER] [--group-deps-to-container] [-rt BASIC_TERMINAL|BASIC_HOOK|JSON]
```

Reports each layer's size, instability, and outgoing dependencies using the
resolved architecture graph. With `--diagram`, it writes the Mermaid diagram
to `<root>_YYYYMMDD_HH_MM.mmd`. Providing `--diagram-filename` also enables
diagram generation, normalizes the filename to the `.mmd` extension, and
overwrites an existing file with that name. `--max-container-levels` must be at
least `1`, and `--group-deps-to-container` groups component dependencies by
their target container. With `BASIC_HOOK`, it exits with `32` when a layer
violates `[tool.pymetrica.allowed_layer_dependencies]`.

## Standalone Console Scripts

`pyproject.toml` also exposes a few convenience entrypoints:

- `pymetrica-run-all`
- `pymetrica-aloc`
- `pymetrica-cc`
- `pymetrica-hv`
- `pymetrica-po`
- `pymetrica-mc`

These map directly to the same implementations used by the main `pymetrica`
subcommands. There are no separate standalone scripts for `status`,
`base-stats`, or `architecture-health`.
