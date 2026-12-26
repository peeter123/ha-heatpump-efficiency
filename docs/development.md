# Development

This page is for contributors. It covers the local checks, the two sets of tests, coverage, the CI jobs and the brand
script.

## Local checks

One command runs every local check:

- ruff check;
- ruff format check;
- the tests in `tests/` under pytest;
- a compile check of the Python folders.

It needs [uv](https://docs.astral.sh/uv/), the only program it takes from `PATH` besides Python. It runs every tool at
an exact version through uv. From the repository root run

```sh
python scripts/lint.py
```

The script prints the versions it uses and runs every step, even after a failure. It exits with:

- 0 when all steps pass;
- 1 when a step fails;
- 2 when uv is missing or a program cannot be started.

Add `--fix` to apply ruff's fixes and the formatter first. The ruff settings are those of Home Assistant core's
`pyproject.toml` at tag 2026.11.2, in `pyproject.toml`.

## The two test sets

- `tests/` checks the pure modules. It runs anywhere, without Home Assistant, and is part of `python scripts/lint.py`.
- `tests_ha/` runs the integration inside Home Assistant's test harness (`pytest-homeassistant`, Home Assistant's own
  test package). It runs in CI, or locally on Linux or macOS, because the harness does not load on Windows.

## Coverage

CI measures the line and branch coverage of the integration over both folders together. The commands below do this
in order:

1. Run the Home Assistant tests.
2. Run the tests in `tests/` and add to the same data.
3. Require every line and branch of `config_flow.py`.
4. Write the JSON report.
5. Run the coverage gate.

To run them all locally, with uv installed, run from the repository root

```sh
uv run --no-project --python 3.14 --with 'pytest-homeassistant[bluetooth]==2026.11.2' --with pytest-cov==7.1.0 --with coverage==7.16.2 pytest tests_ha -p no:respx --cov=custom_components/heatpump_efficiency --cov-branch --cov-report=
uv run --no-project --python 3.14 --with pytest==9.0.3 --with pytest-asyncio==1.4.0 --with tzdata==2026.6 --with pytest-cov==7.1.0 --with coverage==7.16.2 pytest tests --cov=custom_components/heatpump_efficiency --cov-branch --cov-append --cov-report=term-missing
uv run --no-project --python 3.14 --with 'pytest-homeassistant[bluetooth]==2026.11.2' --with pytest-cov==7.1.0 --with coverage==7.16.2 coverage report --include="*/config_flow.py" --fail-under=100
uv run --no-project --python 3.14 --with 'pytest-homeassistant[bluetooth]==2026.11.2' --with pytest-cov==7.1.0 --with coverage==7.16.2 coverage json -o coverage.json
python scripts/coverage_gate.py coverage.json 95
```

The `bluetooth` extra pins `habluetooth`, which the harness needs, to the version of Home Assistant 2026.11.2.

The run of `tests/` uses the pins of `scripts/lint.py` and no Home Assistant.

The Home Assistant tests job also fails when:

- `config_flow.py` has less than 100 % line and branch coverage;
- the integration in total, or any module under `custom_components/heatpump_efficiency/`, has less than 95 %
  coverage.

The gate is `scripts/coverage_gate.py`, which uses the standard library only. It prints each module below the
threshold with its percentage, and the total. It exits with:

- 0 when all of them reach the threshold;
- 1 when one does not, or when the report has no file of the integration;
- 2 when the report cannot be read.

## CI jobs

GitHub runs four jobs on every push and pull request:

- hassfest;
- the HACS action;
- the lint job, which runs `python scripts/lint.py`;
- the Home Assistant tests job.

## Brand images

The brand images are in `custom_components/heatpump_efficiency/brand/`: `icon.png` at 256 px and `icon@2x.png` at
512 px. `scripts/brand.py` generates them. It draws a white outdoor unit with a fan ring and an arrow to the upper
right on a green rounded tile, and uses only the Python standard library.

The geometry in that script is the icon's source. Change it there and run

```sh
python scripts/brand.py
```

to rewrite both PNG files. An optional argument names another output folder. A test redraws the 256 px icon and
compares it with the committed file.
