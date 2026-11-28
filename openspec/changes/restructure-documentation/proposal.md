# Proposal: restructure-documentation

## Why

`README.md` has grown to 790 lines that read like a specification. It mixes three audiences:

- the owner who installs and sets up the integration;
- the owner who wants to know why a figure is what it is (unknown, unavailable, corrected, estimated);
- the contributor who changes the code.

Many sentences run past 40 words, several lines pass 120 characters, and the rules behind an unknown sensor are
spread over the Sensors, Season sensors, Update timing and Definitions sections. The way the code works (a pure,
standard-library core behind thin Home Assistant glue, one read plan per update) is written down nowhere outside
the code and the archived designs. The owner decided on 2026-11-28 to split the README by audience and to explain
the workings with mermaid diagrams.

## What Changes

- **`README.md` becomes the user page.** About 530 lines (owner's decision 2026-11-28), without mermaid:
  - what the integration does, the screenshot, and "How it calculates" in four bullets;
  - installation, setup with every form field, choosing statistics, the sensors and their attributes;
  - the example cards and the example automation (they stay, see the `efficiency-series` requirement "Chart
    examples");
  - removal, known limitations and troubleshooting, with every repair issue title;
  - a Documentation section that links the three files below.

  The text is rewritten shorter: one statement per sentence, lines up to 120 characters. No fact is dropped; each
  moves to the one file that owns it.
- **New `docs/calculation.md`: why a figure is what it is.** Today's Definitions section, reworked: the ratio of
  energy changes, the 0.1 kWh rule, the day start and time zones, the periods, the effective start, the end at the
  last common statistics, external statistics read hourly, unknown or unavailable, the defrost correction and its
  baseline, seasons and the estimated marks. Mermaid diagrams:
  - the four periods on a timeline (start, effective start, end);
  - the decision between a figure, unknown and unavailable;
  - the states of a season sensor (before the first season, running, between seasons).
- **New `docs/architecture.md`: how the code does it.** Mermaid diagrams and the text around them:
  - the pure core and the thin Home Assistant glue, as a module graph;
  - the data flow from the recorder statistics to the sensors, the repair issues and the diagnostics;
  - one update as a sequence (tracker, metadata, first hours, tables, season boundaries, compute, issues);
  - the setup validation order as a flowchart.

  Plus the read schedule and cache (from today's "Update timing and caching"), what a statistics backfill does
  to the cache, and the config entry versions and their migrations (today's "Entries from earlier versions" and the
  dropped price source).
- **New `docs/development.md`.** Today's Development section: the lint entry point, the two test sets, the
  coverage gate, the CI jobs and the brand script.
- **Tests.** `tests/test_integration_files.py` follows the content:
  - the development-commands test reads `docs/development.md`;
  - the migration phrases are checked in `docs/architecture.md` as well as in the README's Setup section;
  - new checks: the README links the three files, each docs file is ASCII, and the diagrams are present as mermaid
    blocks;
  - every other README check stays (form labels, issue titles, season defaults, the cooling unit, YAML examples,
    the version line).
- **Repository guide and constitution.** `AGENTS.md` describes `docs/` as the three documentation files plus the
  README images. In `openspec/config.yaml`, the documentation context and the tasks rule "Update README.md in the
  group that changes behaviour" name the docs files too, so a later behaviour change updates the file that owns
  the fact.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `packaging`: one added requirement, "Documentation by audience": the README links the calculation,
  architecture and development pages; those pages exist in `docs/`, are ASCII, and carry the named mermaid
  diagrams; the development commands in `docs/development.md` equal the CI job.

## Tools checked

- **Mermaid code blocks in Markdown:** used. They are text, so they diff and review like the rest of the docs, and
  they are the owner's standard for architecture diagrams. GitHub renders them on the repository page. That is not
  one of the pinned sources, so it is checked by viewing the pushed pages, not taken from memory.
- **Images (PNG or SVG) drawn by a script or an editor:** not used. They would be a second source to keep in step
  with the text, and a generated image cannot be reviewed as a diff.
- **A documentation site (MkDocs, GitHub Pages):** not used. It would add a build and a host for four pages;
  Markdown files in the repository are enough.
- **Mermaid in the README:** not used. Whether the Marketplace's README view inside Home Assistant renders mermaid
  is not verified, and a raw code block there would make the user page worse. The README links the diagrams.

## Out of scope

- **No behaviour change.** No file under `custom_components/` or `tests_ha/` changes, and the translations stay
  as they are.
- **The quality scale record** stays as it is: every `docs-*` rule it marks `done` is still met by the README or
  one link from it.
- **No release.** There is no change to the integration. The new pages are on GitHub after the push; the next
  release carries them with it. No follow-up change is planned for this.
- **Translated documentation:** none planned.

## Impact

- **New files:** `docs/calculation.md`, `docs/architecture.md`, `docs/development.md`.
- **Changed:** `README.md`, `tests/test_integration_files.py`, `AGENTS.md`, `openspec/config.yaml`.
- **No work branch.** The change touches neither `custom_components/` nor `tests_ha/`, so its commits go to `main`
  directly. Each push follows the leak check and has the owner's go.
- **Live installation:** not touched. Nothing is installed, restarted or reconfigured, and no dashboard changes.
