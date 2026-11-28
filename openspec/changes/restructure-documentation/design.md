# Design: restructure-documentation

## Context

See proposal.md for the motivation. The README is checked by `tests/test_integration_files.py`:

- `test_readme_status_matches_manifest`: the version line and the declared tier;
- `TestReadme`, which checks:
  - the season and unit fields;
  - the defrost setup, read from the text between `## Setup` and `## Sensors`;
  - the firmware entity placeholders;
  - every form label in bold;
  - every repair issue title under `## Troubleshooting`;
  - the development commands, the second `sh` block of `## Development`;
  - the YAML examples.

The `efficiency-series` requirement "Chart examples" places the example cards in the README. The quality scale record
marks the `docs-*` rules `done` against the README, which the manifest's `documentation` URL points at (the
repository page).

The code that the diagrams describe:

- The glue modules import Home Assistant: `__init__.py`, `config_flow.py`, `coordinator.py`, `sensor.py`,
  `issues.py`, `diagnostics.py`, and `const.py` (for `homeassistant.const.Platform`; no pure module imports it).
- The pure modules use the standard library only: `validation.py`, `efficiency.py`, `seasons.py`, `engine.py`,
  `sensor_model.py`, `repairs_model.py`.
- `__init__.py` `async_setup_entry` registers `coordinator.async_refresh_at` with `async_track_utc_time_change`,
  every 5 minutes at second 30 (ha-core: `helpers/event.py` `async_track_utc_time_change`).
- `engine.async_update` runs one update in this order:
  - `_refresh_metadata`;
  - `_refresh_first_hours`;
  - `_read_table` per source, as decided by `efficiency.cache_actions`;
  - `_refresh_boundaries`;
  - `compute`.

  Then `coordinator._async_update_data` logs the read errors that changed and calls
  `issues.async_update_issues`.
- `__init__.async_migrate_entry` takes an entry from minor version 1, 2 or 3 to 4:
  - minor 2 adds the season dates (`validation.with_default_seasons`, `seasons.default_seasons`);
  - minor 3 moves the planned defrost slot (`validation.with_defrost_moved`);
  - minor 4 drops the planned section (`validation.without_planned`).
- `validation.validate` reports the first problem per section, in the order of `validation.ERROR_PRIORITY`.

## Goals / Non-Goals

**Goals:**

- Every fact of today's README has exactly one home after the change, and none is lost.
- The diagrams are drawn from the code as it is at the start of the change, with the module and function behind
  each box or arrow named in the text around it.
- The tests keep checking what they check today, each against the file that now owns the text.

**Non-Goals:**

- No new facts about behaviour. A gap found while rewriting is fixed in the text only when the code already does
  it; anything else goes to `private/BACKLOG.md`.
- No change to the wording of the translations, the issue titles or the form labels.

## Decisions

### D1. One home per fact, tracked in a fact inventory

Group 1 writes `fact-inventory.md` in the change folder. It has one line per paragraph or bullet of today's
README: a short label and its destination (`README#<section>`, `calculation`, `architecture`, `development`, or
`dropped: <reason>`). Every later group ticks the lines it moves, and the review of each group checks its lines
against the old README (`git show <base>:README.md`). A fact may be dropped only when it is superseded or a
duplicate, and that is recorded with its reason.

The main destinations:

| Today's README section                      | Goes to                                                      |
| ------------------------------------------- | ------------------------------------------------------------ |
| Intro, Status, Use cases, Supported devices | README (shortened)                                           |
| Installation, Removing                      | README                                                       |
| Setup, Choosing statistics, ecoGEO example  | README; the validation order is linked to architecture       |
| Setup: "Entries from earlier versions"      | architecture, "Config entry versions"; README keeps one line |
| Changing the cooling unit, mapping later    | README                                                       |
| Sensors, Season sensors (what is shown)     | README                                                       |
| Season sensors (when unknown or kept)       | calculation, "Seasons"                                       |
| Measured versus rated SCOP and SEER         | README                                                       |
| Update timing and caching                   | README: one paragraph; architecture: the read schedule       |
| After a statistics backfill                 | README: reload after a backfill; architecture: the cache     |
| Example cards, Example automation           | README                                                       |
| Known limitations, Troubleshooting          | README; links to calculation for unknown and unavailable     |
| Definitions                                 | calculation; README keeps "How it calculates"                |
| Development                                 | development                                                  |

Alternative: rewrite each file freely and compare at the end. Rejected: in a 790-line rewrite a lost fact goes
unnoticed, and the review has nothing to check against.

### D2. No mermaid in the README

Diagrams live only in `docs/`. The README links them and keeps the error order and the unknown-or-unavailable
rules as short text. Alternative: one simple diagram in the README. Rejected: whether the Marketplace's README view
renders mermaid is not verified, and a raw code block there would make the user page worse.

### D3. The seven diagrams

The diagram types are all ones GitHub renders: `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `gantt`. A
diagram only shows what the text next to it also says, so the text stays complete without it.

| No. | File        | Diagram                     | Type            | Drawn from                                                                       |
| --- | ----------- | --------------------------- | --------------- | -------------------------------------------------------------------------------- |
| 1   | calculation | Periods on a timeline       | gantt           | `efficiency.period_ranges`, `effective_start`, `coverage_end`                    |
| 2   | calculation | Figure, unknown, or unavail | flowchart       | `engine.compute`, `failed_sources`, `service_read_failed`, `efficiency.ratio`    |
| 3   | calculation | Season sensor states        | stateDiagram-v2 | `seasons.seasons_since`, `season_points`, `engine._season_result`                |
| 4   | arch.       | Pure core and thin glue     | flowchart       | the package's imports                                                            |
| 5   | arch.       | Data flow                   | flowchart       | `coordinator.RecorderReader`, `engine.async_update`, `sensor.py`, `issues.py`    |
| 6   | arch.       | One update                  | sequenceDiagram | `__init__.async_setup_entry`, `coordinator._async_update_data`, `engine`         |
| 7   | arch.       | Setup validation order      | flowchart       | `validation.validate`, `validation.ERROR_PRIORITY`                               |

Diagram 1 is a gantt with fixed example dates: an example "now" of 28 November 2026 at 10:20, and a history that
starts on 13 November 2026 at 14:00. Its bars are today, month to date, year to date and rolling 12 months, with
month to date, year to date and rolling 12 months cut to 14 November 2026, the effective start. If the gantt does
not read well on GitHub at phone width, it becomes a flowchart of start, effective start and end. The choice is
recorded in tasks.md when made.

Mermaid text stays ASCII, as the pages' ASCII test requires: `-->` arrows and plain labels.

Alternative: draw the diagrams as SVG files. Rejected in the proposal.

### D4. The tests follow the text

- `test_development_commands_equal_the_workflow` reads `docs/development.md` and its coverage `sh` block. That is
  the block that holds `coverage_gate.py`, found by content, not by position.
- `test_defrost_setup_is_documented` keeps its Setup checks. It reads the migration phrases ("Entries from earlier
  versions", "moved once") from `docs/architecture.md`. The checks for superseded text ("two optional slots",
  "Planned (not used yet)", "**Price source:**") run over all four pages.
- New tests, one per scenario of "Documentation by audience":
  - the README links the pages;
  - the pages are ASCII;
  - the calculation diagrams;
  - the architecture diagrams, with every module named;
  - the development commands.

  The mermaid blocks are found as fenced blocks that open with three backticks and `mermaid`.
- Every other README check stays unchanged. The section bounds the tests cut at (`## Setup`, `## Sensors`,
  `## Troubleshooting`) stay as headings in the README.

### D5. The constitution names the pages

`openspec/config.yaml`:

- The context line "Documentation: README.md is the entry point ..." also names `docs/calculation.md`,
  `docs/architecture.md` and `docs/development.md` as the homes of the calculation rules, the code structure and
  the development steps.
- The tasks rule "Update README.md in the group that changes behaviour; never collect docs into a final group"
  becomes "Update the documentation file that owns the fact (README.md or docs/) in the group that changes
  behaviour; never collect docs into a final group".

`AGENTS.md`: the `docs/` line lists the three pages and the README images.

### D6. Commits on main

The change touches neither `custom_components/` nor `tests_ha/`. Under the packaging requirement "Work branch for
changes to the integration or its tests", it is not built on a work branch: each group commits to `main` after
`python scripts/lint.py` passes and its review is clean. Pushes are not part of the groups. The final group pushes
`main` once, after the leak check and with the owner's go, and then checks the rendering on GitHub.

## Risks / Trade-offs

- [A fact is lost or changed in the rewrite] -> the fact inventory (D1), and a review per group against the old
  README.
- [A diagram drifts from the code] -> each diagram names its functions (D3). The architecture test checks that
  every module is named, so a new module fails the test until it is documented.
- [A mermaid syntax error shows as an error box on GitHub] -> the live check in the final group views every page
  after the push. Fixes go in one more commit on `main`.
- [Links from outside to README anchors such as `#definitions` break] -> the README is the only page linked from
  the manifest and the Marketplace, and those link the page, not an anchor. The README keeps a short "How it
  calculates" section that links `docs/calculation.md`.
- [The Marketplace view of the README shows relative links that do not resolve] -> unverified. The links are
  relative paths, which GitHub resolves. If the live check finds them broken in the Marketplace, they become
  absolute GitHub URLs in a fix commit.

## Migration Plan

Docs only: no code, no release, and nothing on the live installation. A rollback is a revert of the change's
commits on `main`.
