# packaging Specification

## Purpose

Describes how the integration is distributed and checked so that other Home Assistant owners can install it through
Home Assistant's built-in Marketplace: the repository layout and manifest, the licence, the brand image, the automated checks, the absence of private
text in tracked files, and releases.

## Requirements

### Requirement: Installable through the Marketplace
The repository SHALL be installable through Home Assistant's built-in Marketplace from its GitHub link as an
integration: a root `hacs.json` (which the Marketplace reads) with the display name "Heat Pump Efficiency" and a
minimum Home Assistant version, and the integration in `custom_components/heatpump_efficiency/` with a manifest whose
`documentation` and `issue_tracker` URLs point to the public GitHub repository and whose `codeowners` names the
owner's GitHub handle.

#### Scenario: Manifest has no placeholders
- **WHEN** the test suite reads `manifest.json`
- **THEN** `documentation` is `https://github.com/peeter123/ha-heatpump-efficiency`, `issue_tracker` is that URL
  followed by `/issues`, `codeowners` is `["@peeter123"]`, and no manifest value contains the text `PLACEHOLDER`

#### Scenario: Add as custom repository (live check)
- **WHEN** an owner opens Settings, Marketplace, chooses Add from link with the repository URL, installs it and
  restarts Home Assistant
- **THEN** "Heat Pump Efficiency" can be added from Settings, Devices and services

### Requirement: Open source licence
The repository SHALL carry an MIT licence in a root `LICENSE` file, naming the copyright holder and the year 2026.

#### Scenario: Licence file present
- **WHEN** the test suite reads `LICENSE`
- **THEN** it starts with "MIT License" and contains a "Copyright (c) 2026" line

### Requirement: Own brand image
The integration SHALL ship its icon in `custom_components/heatpump_efficiency/brand/` as `icon.png` (256 by 256 px) and
`icon@2x.png` (512 by 512 px): a #44882e rounded tile, transparent outside the tile, with white line art of an
outdoor unit whose fan ring a bold arrow breaks out of to the upper right. No logo or dark files are shipped.

#### Scenario: Icon files
- **WHEN** the test suite decodes both PNG files
- **THEN** each is RGBA at its stated size, a corner pixel is fully transparent, a pixel inside the tile away from
  the line art is opaque #44882e, and a pixel on the cabinet outline is opaque white

#### Scenario: Integrations list (live check)
- **WHEN** an owner with the released version opens Settings, Devices and services
- **THEN** the Heat Pump Efficiency entry shows the green tile icon, not the placeholder, in light and in dark mode

### Requirement: Reproducible brand image
The repository SHALL contain a script that uses only the Python standard library and redraws the brand images
from the icon's geometry, writing the same pixels as the committed files.

#### Scenario: Committed icon matches the generator
- **WHEN** the test suite draws the 256 px icon with the script's drawing function
- **THEN** every pixel matches the committed `icon.png` within one step per channel

### Requirement: Automated checks
GitHub Actions SHALL run hassfest, the HACS action for category integration, the repository's lint entry point
(`python scripts/lint.py`, see "One lint entry point") and the Home Assistant tests on every push and pull request.

#### Scenario: Workflow file
- **WHEN** the test suite reads the workflow file in `.github/workflows/`
- **THEN** it triggers on push and pull request and has a hassfest job, a HACS job with category integration, a
  job that runs `python scripts/lint.py`, and a Home Assistant tests job

#### Scenario: First push (live check)
- **WHEN** `main` is pushed to GitHub
- **THEN** all four jobs pass before a release is created

### Requirement: Leak check before every push
Before every push, the tracked files SHALL be checked against two pattern lists kept in the git-ignored `private/`
folder: one of installation identifiers, host names and personal paths, and one of AI model names. The messages of
the commits to be pushed SHALL be checked against the first list only, so a co-author line naming a model is
allowed. A push SHALL NOT happen while any pattern matches.

#### Scenario: Clean tree (live check)
- **WHEN** the squashed tree is checked with both lists and its commit message with the first list before the first
  push
- **THEN** no tracked file and no commit message matches, and only then is `main` pushed

#### Scenario: Co-author line (live check)
- **WHEN** a commit to be pushed has a co-author line that names a model, and its tree and the rest of its message
  match no pattern
- **THEN** the leak check passes

#### Scenario: Match found (live check)
- **WHEN** a pattern matches a tracked file
- **THEN** the push is stopped, the file is fixed in a new commit (or the squash is redone before the first push),
  and the check runs again

### Requirement: Releases
Each version SHALL be published as a GitHub release, not only a tag, whose tag is `v` followed by the manifest
`version`, created only after the checks of that commit pass.

#### Scenario: First release (live check)
- **WHEN** version 0.1.0 is released
- **THEN** the tag `v0.1.0` points at a commit whose manifest version is `0.1.0` and whose checks passed, and it is
  offered as the latest version

#### Scenario: A later release (live check)
- **WHEN** a later version is released
- **THEN** the tag `v` plus that version points at a commit whose manifest version is that version and whose checks
  passed, and the Marketplace offers it as the latest version

### Requirement: Manifest categories
The manifest SHALL list the categories `climate.heat_pumps_air_conditioning` and `energy.meters_monitoring`, in that
order, and no `connectivity`. Its keys SHALL be sorted with `domain` and `name` first and the others in alphabetical
order.

#### Scenario: Categories in the manifest
- **WHEN** the test suite reads `manifest.json`
- **THEN** `categories` is `["climate.heat_pumps_air_conditioning", "energy.meters_monitoring"]`, no category is
  listed together with its own subcategory, there is no `connectivity` key, and the keys after `domain` and `name`
  are in alphabetical order

#### Scenario: No categories warning (live check)
- **WHEN** the HACS action runs on a pushed commit of this change
- **THEN** its log has no "manifest has no categories" warning

### Requirement: Quality scale record
`custom_components/heatpump_efficiency/quality_scale.yaml` SHALL list every rule of Home Assistant's Integration
Quality Scale at the target Core version, each as `done` or `todo`, or as a status with a comment; every `exempt`
and every `todo` SHALL carry a comment that gives the reason.

#### Scenario: Every rule listed
- **WHEN** the Home Assistant tests in CI load the record
- **THEN** its rule names equal the 54 rules of the scale at the target Core version, and every value is `done`,
  `todo`, or a mapping with a status of `done`, `todo` or `exempt` and a non-empty comment

#### Scenario: Exempt without a reason
- **WHEN** a rule in the record is `exempt` without a comment, or `todo` without a comment
- **THEN** the record test fails

### Requirement: Home Assistant tests
The repository SHALL have tests that run the integration inside Home Assistant's test harness, kept apart from the
tests of the pure modules, using Home Assistant's test package `pytest-homeassistant` at an exact version that
equals the target Home Assistant version or the newest version before it, run through uv on Python 3.14.

#### Scenario: Pinned test package
- **WHEN** the test suite reads the workflow file in `.github/workflows/`
- **THEN** the Home Assistant tests job installs `pytest-homeassistant` with an exact `==` version, and no
  `pytest-homeassistant-custom-component`, with Python 3.14, and runs the tests in `tests_ha/`, and the tests in
  `tests/` import only the standard library, pytest and the repository's own modules

#### Scenario: Harness runs in CI (live check)
- **WHEN** a commit is pushed
- **THEN** the Home Assistant tests job starts Home Assistant's test instance, loads the integration as a custom
  integration and passes

### Requirement: Config flow fully covered
The Home Assistant tests SHALL cover every line and branch of the config flow module, and the CI job SHALL fail when
that coverage is below 100 %.

#### Scenario: Coverage gate in the workflow
- **WHEN** the test suite reads the workflow file
- **THEN** the Home Assistant tests job measures coverage of the integration and fails under 100 % for
  `config_flow.py`

#### Scenario: Coverage met (live check)
- **WHEN** the Home Assistant tests job runs on a pushed commit of this change
- **THEN** its coverage report shows 100 % for `config_flow.py` and the job passes

### Requirement: Work branch for changes to the integration or its tests
A change that touches `custom_components/` or `tests_ha/` SHALL be built on a work branch named
`change/<change-id>`. After each task group's commit and the leak check, the branch SHALL be pushed with the owner's
go, and the next group SHALL start only when CI passes. History SHALL be rewritten only for a group's fix commit on
the work branch, never on `main`.

#### Scenario: Group passes (live check)
- **WHEN** a group's commit is pushed to the work branch and every CI job passes
- **THEN** the next group starts from that commit

#### Scenario: Group fails in CI (live check)
- **WHEN** a CI job fails on a group's commit
- **THEN** one commit with the subject "Fix group <n> of <change-id>: ..." fixes it, is pushed the same way, and the
  next group starts only on green

#### Scenario: Fix commit fails in CI (live check)
- **WHEN** a CI job fails on a group's fix commit
- **THEN** the fix commit is amended, the work branch is force-pushed with the owner's go, and the group still has
  exactly one fix commit

#### Scenario: Change complete (live check)
- **WHEN** the last group passes CI
- **THEN** `main` is fast-forwarded to the work branch, keeping every group commit, pushed with the owner's go, and
  the remote work branch is deleted with the owner's go

### Requirement: Lint with Home Assistant core's ruff settings
The repository SHALL lint and format its Python code with ruff, using the ruff settings of Home Assistant core's
`pyproject.toml` at the target Home Assistant tag and the ruff version core pins at that tag, changed only where a
path names core's layout. The source tag and the version SHALL be named in the configuration, and the
configuration SHALL keep core's complexity limit.

#### Scenario: Settings name their source
- **WHEN** the test suite reads `pyproject.toml`
- **THEN** a comment names core's `pyproject.toml`, the tag and the ruff version, ruff's `required-version` names
  that version, `C` is selected and `max-complexity` is 25

#### Scenario: Version matches the lint entry point
- **WHEN** the test suite reads `pyproject.toml` and `scripts/lint.py`
- **THEN** the ruff version in `required-version` equals the exact version the lint entry point runs

#### Scenario: No exemptions left for the tests
- **WHEN** the test suite reads the per-file ignores in `pyproject.toml`
- **THEN** no entry for `tests/` ignores the pytest-style rules (`PT009`, `PT027`) or the docstring rules (`D1`)

#### Scenario: Lint clean in CI (live check)
- **WHEN** a commit is pushed
- **THEN** the lint job's ruff check and ruff format check pass with no findings

### Requirement: One lint entry point
The repository SHALL have one lint entry point, `scripts/lint.py`, using only the Python standard library, that
runs ruff check, ruff format check, the tests in `tests/` and a compile check of the Python folders. It SHALL run
every tool through uv or uvx at an exact version, never from PATH, and print the versions it uses.

#### Scenario: Pinned tools
- **WHEN** the test suite reads `scripts/lint.py`
- **THEN** ruff, pytest, pytest-asyncio and tzdata each appear with an exact version

#### Scenario: uv missing
- **WHEN** the lint entry point runs and uv cannot be found
- **THEN** it prints that uv is needed and exits with 2

#### Scenario: Exit status
- **WHEN** the lint entry point finishes
- **THEN** it exits with 0 when every check passes, 1 when any check fails, and 2 when uv is missing or a
  program cannot be started

#### Scenario: Fix mode
- **WHEN** the lint entry point runs with `--fix`
- **THEN** it applies ruff's fixes and the formatter first, then runs every check

#### Scenario: Runs on Windows (live check)
- **WHEN** the lint entry point runs on a Windows machine
- **THEN** the tests in `tests/` run in an environment without Home Assistant, so no Home Assistant plugin loads,
  and they pass

### Requirement: Tests in the pytest style
The tests in `tests/` SHALL be pytest tests: plain `assert` statements, pytest fixtures and helpers, no
`unittest.TestCase`, and a docstring on every test module, class and function. Converting the tests SHALL NOT
lose a test.

#### Scenario: No unittest test cases
- **WHEN** the test suite reads the files in `tests/`
- **THEN** none imports `unittest` other than `unittest.mock`, and none defines a `TestCase` subclass

#### Scenario: No test lost (live check)
- **WHEN** pytest collects `tests/` after the conversion to pytest style
- **THEN** it collects at least 469 tests, and every test name from before the conversion (taken from the
  inventory `openspec/changes/archive/2026-11-27-adopt-ruff-lint/test-inventory.txt`) is still collected, or is
  listed there with the tests that replace it

### Requirement: Declared tier matches the record
The manifest's `quality_scale` SHALL be the highest tier (bronze, silver, gold or platinum) for which every rule of
that tier and of the tiers below it is `done` or `exempt` in the record.

#### Scenario: Gold declared
- **WHEN** the Home Assistant tests in CI compare the manifest with the record, and every bronze, silver and gold
  rule is `done` or `exempt` while `strict-typing` (platinum) is `todo`
- **THEN** the manifest's `quality_scale` is `gold` and the test passes

#### Scenario: Claimed tier not met
- **WHEN** the manifest declares a tier for which a rule of that tier or a tier below is `todo`
- **THEN** the record test fails and names the rule

#### Scenario: Higher tier not claimed
- **WHEN** every rule of a tier above the declared one and of the tiers in between is `done` or `exempt`
- **THEN** the record test fails, so the manifest always shows the tier the record supports

### Requirement: Integration coverage gate
CI SHALL measure the line and branch coverage of `custom_components/heatpump_efficiency/` over the tests in
`tests/` and `tests_ha/` together, and SHALL fail when the total or any single module is below 95 %.

#### Scenario: Gate in the workflow
- **WHEN** the test suite reads the workflow file
- **THEN** the Home Assistant tests job runs both test folders under coverage of the integration, combines the
  results, and runs the coverage gate with a threshold of 95

#### Scenario: Module below the threshold
- **WHEN** the coverage gate reads a report in which one module is at 94 % and the total is at 97 %
- **THEN** it exits non-zero and names that module

#### Scenario: Every module covered
- **WHEN** the coverage gate reads a report in which the total and every module are at 95 % or more
- **THEN** it exits with 0

#### Scenario: Gate met (live check)
- **WHEN** the Home Assistant tests job runs on a pushed commit of this change
- **THEN** the total and every module are at 95 % or more, `config_flow.py` is at 100 %, and the job passes

### Requirement: Documentation by audience
The repository SHALL document the integration in four Markdown files by audience: `README.md` for the owner who
installs and sets it up, `docs/calculation.md` for the rules behind every figure, `docs/architecture.md` for how
the code works, and `docs/development.md` for contributors. The README SHALL link the three `docs/` files. Each
file SHALL be ASCII, and only the `docs/` files SHALL carry mermaid diagrams.

#### Scenario: README links the pages
- **WHEN** the test suite reads `README.md`
- **THEN** it has a `## Documentation` section that links `docs/calculation.md`, `docs/architecture.md` and
  `docs/development.md`, each file exists, and the README contains no mermaid block

#### Scenario: Pages are ASCII
- **WHEN** the test suite reads `README.md` and the three `docs/` files
- **THEN** every one of them is ASCII

#### Scenario: Calculation diagrams
- **WHEN** the test suite reads `docs/calculation.md`
- **THEN** it contains at least three mermaid blocks, one of them a `stateDiagram-v2` (the states of a season
  sensor), and sections on the periods, on unknown or unavailable, on the defrost correction and on seasons

#### Scenario: Architecture diagrams
- **WHEN** the test suite reads `docs/architecture.md`
- **THEN** it contains at least four mermaid blocks, one of them a `sequenceDiagram` (one update), and names every
  Python module of `custom_components/heatpump_efficiency/`

#### Scenario: Development commands equal the workflow
- **WHEN** the test suite reads `docs/development.md` and the workflow file in `.github/workflows/`
- **THEN** the commands of its coverage block equal those of the Home Assistant tests job, in the same order,
  followed by the coverage gate command, and it names `python scripts/lint.py`

#### Scenario: Diagrams render on GitHub (live check)
- **WHEN** the commit that adds the `docs/` files is pushed and its pages are opened on GitHub
- **THEN** every mermaid block renders as a diagram, with no "Unable to render" error
