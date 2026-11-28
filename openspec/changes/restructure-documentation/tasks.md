# Tasks: restructure-documentation

The change touches neither `custom_components/` nor `tests_ha/`, so there is no work branch: each group commits to
`main` after `python scripts/lint.py` exits 0 and its review is clean (design D6). Nothing is pushed before group 5.
The base for every comparison with the old README is the commit that adds these planning artifacts
(`git show <base>:README.md`). Writing rules for every page:

- one statement per sentence, aiming at 25 words, none over 40 without a reason;
- lines up to 120 characters, absolute dates, the present tense, no emoji, ASCII only;
- a number and its unit stay on one line; the pages are ASCII, so there is no no-break space between them.

## 1. Fact inventory, constitution and the development page

- [x] 1.1 Write `openspec/changes/restructure-documentation/fact-inventory.md` as in design D1. It has one line
  per paragraph, bullet and table of the old README, in README order, with a short label, its destination and an
  unticked box. The destination is `README#<section>`, `calculation`, `architecture`, `development` or
  `dropped: <reason>`. Verify: every `##` and `###` heading of the old README has at least one line, and every
  line has a destination.
- [x] 1.2 Amend `openspec/config.yaml` and `AGENTS.md` as in design D5: the documentation context line, the tasks
  rule on updating the file that owns the fact, and the `docs/` line of the layout. Verify: `openspec validate
  restructure-documentation --strict` passes, and neither file still says that `docs/` holds only images.
- [x] 1.3 Create `docs/development.md` from the README's Development section. It covers the lint entry point and
  its exit codes, the two test sets, the coverage commands and the gate, the CI jobs and the brand script. Rewrite
  the prose by the writing rules and keep the commands byte for byte. In the README, the Development section
  becomes one sentence that links `docs/development.md`. Tick the inventory lines it moves. Verify: every
  development line of the inventory is ticked.
- [x] 1.4 Update `tests/test_integration_files.py` (design D4): `test_development_commands_equal_the_workflow`
  reads `docs/development.md` and finds the coverage block by its `coverage_gate.py` line; it also checks that the
  page names `python scripts/lint.py`. Add the ASCII test of the scenario "Pages are ASCII" over `README.md` and
  `docs/development.md`. Verify: `python scripts/lint.py` exits 0.

## 2. The calculation page

- [x] 2.1 Create `docs/calculation.md` from the README's Definitions section and the inventory lines marked
  `calculation`, such as when a season sensor is unknown or keeps its figures. Sections: the efficiency as a ratio
  of energy changes; the 0.1 kWh rule; when a day starts; periods; the effective start; the end at the last common
  statistics; external statistics read hourly; unknown or unavailable; the defrost correction and its baseline;
  seasons; estimated marks. Keep every worked example with its numbers. Verify: every `calculation` line of the
  inventory is ticked, and each example's numbers equal the old README's.
- [x] 2.2 Draw diagrams 1 to 3 of design D3 in `docs/calculation.md`:
  - the periods as a gantt with the example dates of D3;
  - the figure, unknown or unavailable decision as a flowchart;
  - the states of a season sensor as a `stateDiagram-v2`.

  Next to each diagram, name the functions it is drawn from. Verify: each diagram matches its functions in the
  code, as checked in the group's review, and renders in a local mermaid preview (an editor's Markdown preview or
  the Mermaid Live Editor). Record in this task whether the gantt is kept or replaced by a flowchart (D3).
  Decision 2026-11-28: the gantt is kept. All three diagrams render with the Mermaid CLI 11.4.2. Month to date is
  cut to 14 November 2026 too, as the code computes, so three of the four bars start on that day.
- [x] 2.3 In the README, replace the Definitions section with "How it calculates": four bullets (the ratio of
  energy changes, the 0.1 kWh rule, never a partial figure, unknown versus unavailable) and a link to
  `docs/calculation.md`. Change the README's references to "Definitions" into links to the matching sections of
  `docs/calculation.md`. Verify: no README text says "under Definitions" or "in the definitions".
- [x] 2.4 Add the test of the scenario "Calculation diagrams" and add `docs/calculation.md` to the ASCII test.
  Verify: `python scripts/lint.py` exits 0.

## 3. The architecture page

- [x] 3.1 Create `docs/architecture.md` from the inventory lines marked `architecture`:
  - the read schedule and cache (from "Update timing and caching");
  - what a backfill does to the cache;
  - the boundary reads of finished seasons;
  - the setup validation order;
  - "Config entry versions and migrations", which holds "Entries from earlier versions", the moved defrost slot
    and the dropped price source, with the minor versions of `__init__.async_migrate_entry`.

  Add a module table that names every Python module of `custom_components/heatpump_efficiency/`, marks it glue or
  pure, and says in one line what it does. Verify: every `architecture` line of the inventory is ticked.
- [x] 3.2 Draw diagrams 4 to 7 of design D3 in `docs/architecture.md`:
  - the pure core and thin glue as a flowchart of the imports;
  - the data flow;
  - one update as a `sequenceDiagram`;
  - the setup validation order as a flowchart.

  Next to each diagram, name the functions it is drawn from. Verify: the module graph's arrows equal the package's
  `from .` imports, the sequence follows `engine.async_update` and `coordinator._async_update_data`, the validation
  order equals `validation.ERROR_PRIORITY`, and each diagram renders in a local mermaid preview.
- [x] 3.3 In the README:
  - Setup keeps one sentence on entries from earlier versions, with a link to the architecture section.
  - "Update timing and caching" becomes one paragraph: every 5 minutes at second 30, at most about one 5-minute
    period old, completed history cached. It links the read schedule.
  - "After a statistics backfill" says when to reload the entry and links the cache section.
  - "Choosing statistics" keeps the error order as text and links the validation flowchart.

  Verify: the Setup section still contains "Entries from earlier versions" as a link text or sentence, and every
  inventory line of these sections is ticked.
- [x] 3.4 Update `tests/test_integration_files.py` (design D4): `test_defrost_setup_is_documented` reads "moved
  once" from `docs/architecture.md`, and its checks for superseded text run over all four pages. Add the test of
  the scenario "Architecture diagrams", and add `docs/architecture.md` to the ASCII test. Verify: `python
  scripts/lint.py` exits 0.

## 4. The README as the user page

- [x] 4.1 Rewrite the remaining README sections by the writing rules, in this order: intro, Status, Use cases,
  Supported heat pumps, Installation, Setup, Sensors, Example dashboard cards, Example automation, Removing the
  integration, Known limitations, Troubleshooting, Documentation, License. Keep the headings `## Setup`,
  `## Sensors` and `## Troubleshooting`, every bold form label, every repair issue title, the season defaults,
  the cooling unit factor and every YAML block unchanged in content. Verify: the README is at most about 530
  lines, and every `README#...` line of the inventory is ticked.
  Decision 2026-11-28 (owner): the target is about 530 lines, not 350. The README facts, the example cards and the
  example automation stay in the README. A first rewrite at 591 lines got a tighter pass with denser prose, which
  reached 526 lines. A further cut would move README facts to the docs pages, so the owner accepted that size.
  Real facts the tighter pass dropped are restored, which brings the README to 539 lines.
- [x] 4.2 Add the `## Documentation` section: one line each for `docs/calculation.md`, `docs/architecture.md` and
  `docs/development.md`, saying who the page is for. Verify: the three links resolve as relative paths from the
  repository root.
- [x] 4.3 Add the test of the scenario "README links the pages" (the links, the files exist, no mermaid block in
  the README). Verify: `python scripts/lint.py` exits 0, and every line of `fact-inventory.md` is ticked or marked
  `dropped` with a reason.

## 5. Push and live check

- [x] 5.1 Run the leak check of the packaging requirement "Leak check before every push" on the tracked files and
  the messages of the commits to be pushed. Then push `main` (needs the owner's go). Verify: the leak check finds
  nothing, and every CI job of the pushed commit passes.
  Done 2026-11-28: the leak check found nothing; `main` was pushed at a2b74be with the owner's go, and every job of
  CI run "Validate" passed (lint and tests, Home Assistant tests, HACS validation, hassfest).
- [x] 5.2 Live check on GitHub, for the scenario "Diagrams render on GitHub": open the README and the three
  `docs/` pages on the repository page. Every mermaid block renders with no error, the gantt reads at phone width,
  and the README's links open the pages. Verify: record the outcome in this task with the date. A broken diagram
  or link gets one fix commit on `main`, pushed after the leak check with the owner's go.
  Done 2026-11-28 (owner): all seven diagrams render on GitHub with no error, the gantt reads at phone width, and
  the three links of the README's Documentation section open the pages. No fix commit was needed.
- [x] 5.3 Optional, needs the owner's go because it reads the live installation: open the repository in the Home
  Assistant Marketplace and check how the README renders there, including the relative links (design, Risks).
  Verify: record the outcome in this task with the date. Broken links there become absolute GitHub URLs in a fix
  commit, as in 5.2.
  Done 2026-11-28 (owner's go): the Marketplace reads the README at the latest release tag (`ref` `v0.3.0`), not
  at `main`, so it still shows the 790-line README of that release. The new README and its links reach the
  Marketplace with the next release; the link check moves to that release.

## Workflow follow-up

- Whole-change review, then sync the `packaging` delta and archive the change.
- Update the project's hub note in the knowledge base with the new documentation layout.
