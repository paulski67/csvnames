# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

`csvnames` is a dependency-free Python (3.9+) command-line tool that prints people's names from a CSV file, detecting the name columns automatically. See `README.md` for user-facing options.

## Commands

```
python -m venv .venv && .venv/Scripts/python -m pip install -e ".[dev]"   # setup (Windows path; bin/ on Unix)
.venv/Scripts/python -m pytest                       # all tests
.venv/Scripts/python -m pytest tests/test_core.py::test_format_name   # one test
.venv/Scripts/ruff check . && .venv/Scripts/ruff format --check .     # lint + format, as CI runs them
.venv/Scripts/csvnames examples/people.csv -n 5      # run the CLI
```

CI (`.github/workflows/ci.yml`) runs ruff and pytest on Linux, Windows and macOS with Python 3.9 and 3.13 (3.9 is skipped on Linux, which no longer provides it).

## Architecture

- `src/csvnames/core.py` holds the logic, with no I/O beyond reading a given text stream. `detect_columns` picks the name columns: an explicit `--name` (full-name column) wins, then explicit `--first`/`--last`, then auto-detection, which prefers a first/last pair over a full-name column. Header matching is loose: it ignores case, spaces and hyphens (`_normalise`). `read_names` yields formatted names and skips blank ones.
- `src/csvnames/cli.py` handles argparse, opening the file or stdin, `--unique`/`--sort`/`--limit`/`--count`, and exit codes (0 success, 1 file missing or undecodable, 2 bad options or no name column). It is exposed as the `csvnames` console script and through `python -m csvnames`.
- `src/csvnames/__init__.py` holds `__version__`, which must be kept in step with `version` in `pyproject.toml`.

## Gotchas

- Encoding: files are read as `utf-8-sig` by default, which handles Excel's BOM. When stdout isn't a terminal, the CLI forces UTF-8 output, because on Windows piped output would otherwise use cp1252 (`test_piped_output_is_utf8` covers this).
- Modules use `from __future__ import annotations` so that `X | None` hints work on Python 3.9. Keep that import in any new module.
- `examples/people.csv` is 1,000 rows of generated mock data, and `test_bundled_example` expects exactly 1,000 names.
