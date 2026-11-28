# Spec Delta

## ADDED Requirements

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
