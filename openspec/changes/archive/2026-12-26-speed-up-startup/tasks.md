# Tasks: speed-up-startup

The change touches `custom_components/` and `tests_ha/`, so it is built on the work branch `change/speed-up-startup`,
created from `main` before the first planning-artifact commit. The owner decided on 2026-12-26 to finish groups 1 to 4
locally, without a push and a CI run after each group; `tests_ha/` ran on Linux after group 4 instead. CI therefore runs
for all groups at once in 5.1, before `main` moves. Only group 5 touches the live installation.

## 1. Read durations

- [x] 1.1 In `engine.py`, add the timing reader and the records of the first and the latest update (design D5), and
  `timings` in `diagnostics_data`. Add tests to `tests/test_engine.py` with a fake clock for the `period-efficiency`
  scenarios "Durations of the first update" and "Diagnostics during the first update", and for a failed read. Verify:
  `python scripts/lint.py` exits 0.
- [x] 1.2 Extend `tests_ha/test_diagnostics.py`: the diagnostics of a loaded entry hold `timings` and can be written as
  JSON. Verify: `python scripts/lint.py` exits 0; the CI run is the check of the harness.
- [x] 1.3 Name the durations in the README's Diagnostics section and in the data flow of `docs/architecture.md`, and say
  that a duration includes the wait for the recorder. Verify: every key the docs name exists in `diagnostics_data`.

## 2. Months from the first-hours read

- [x] 2.1 In `engine.async_update`, read the recent tables before the first hours (design D3, "Order of the reads").
  Update the module docstring and the tests that check the order. Verify: `python scripts/lint.py` exits 0.
- [x] 2.2 Return the month rows and their window from `read_first_hours`, and build the `month` table from them when
  the condition of design D3 holds. Add tests for:
  - the scenario "Month read of the first hours fails";
  - an entry without a season;
  - the first update of a month with a season, which reads the months separately;
  - a statistic that lags at the start of the month, which stays uncovered and is read again.

  Verify: `python scripts/lint.py` exits 0.
- [x] 2.3 Add the comparison test of the scenario "Same figures" to `tests/test_engine.py`: a reference that computes
  every result from separate, contiguous reads, compared over several dates, Europe/Amsterdam and Asia/Kolkata, with and
  without seasons and a defrost statistic. Verify: it passes, and fails when a month row is left out on purpose.
- [x] 2.4 Update "One update" with its sequence diagram and "The cache" in `docs/architecture.md`. Verify: the steps and
  the diagram match `engine.async_update`.

## 3. Only the days that are used

- [x] 3.1 In `efficiency.py`, return disjoint windows per table from `history_windows`, and move `TableRead`,
  `period_energy`, `cache_actions` and `coverage` to several windows (design D4). In `engine.py`, read one part per
  window and join the rows, and show the windows in the diagnostics. Update the tests that use the single window. Add
  tests for:
  - the scenarios "Days a year apart" and "One part of the days fails";
  - ranges that touch, which become one window;
  - no day counted twice at the end of a part.

  Verify: `python scripts/lint.py` exits 0, and the comparison test of 2.3 passes unchanged.
- [x] 3.2 Add the test of the scenario "First update after a load": one read of the whole history, and no other read of
  more than two months. Verify: `python scripts/lint.py` exits 0.
- [x] 3.3 Update "The cache" in `docs/architecture.md` with the parts of the day table, and the diagnostics text in the
  README where it names the windows. Verify: neither describes one window per table any more.

## 4. Loading in the background

- [x] 4.1 In `sensor.py`, make a sensor without a result unavailable (design D2), with the ha-core citation. In
  `__init__.py`, run the first update as a background task after the platforms (design D1). Verify:
  `python scripts/lint.py` exits 0.
- [x] 4.2 In `tests_ha/`, make the shared helpers wait for background tasks, and add tests with a reader held by an
  event for the scenarios:
  - "Setup while the recorder is slow";
  - "Five-minute update during the first update";
  - "Unloaded during the first update";
  - "Before the first result", for period and season sensors;
  - "Unknown after the first result".

  Also test that an unexpected error in the first update leaves the entry loaded and the sensors unavailable, and that
  the next 5-minute update recovers. Verify: `python scripts/lint.py` exits 0; the CI run is the check of the harness,
  with the coverage gate met.
- [x] 4.3 Update the docs:
  - README: the update timing, "Sensors are unavailable", and a note for automations that run at start-up;
  - `docs/calculation.md`: "Unknown or unavailable" and the season sensor states, with their diagrams;
  - `docs/architecture.md`: the read schedule and the sequence diagram.

  Verify: no text says that the setup waits for the first read.
- [x] 4.4 Set the manifest `version` and the README's Status section to 0.4.0. Verify: they match, and
  `python scripts/lint.py` exits 0.

## 5. Release and live check

- [x] 5.1 [User authorization: pushes the work branch] After the whole-change review, run the leak check and push
  `change/speed-up-startup`. It includes a fix outside this change: the workflow pins `habluetooth` through the
  `bluetooth` extra of `pytest-homeassistant`, because a newer release breaks the harness. Verify: every CI job passes on
  the work branch.
- [x] 5.2 [User authorization: pushes `main`, deletes the remote work branch] When 5.1 is green,
  fast-forward `main` to the work branch, run the leak check and push `main`. Delete the remote work branch. Verify: all
  CI jobs pass on `main`.
- [x] 5.3 [User authorization: tag and release] Tag `v0.4.0` on that commit and publish a GitHub release. Its notes name
  the background loading, the sensors being unavailable until the first result, the fewer reads and the read
  durations. Verify: `gh release view v0.4.0`, and the Marketplace offers 0.4.0.
- [x] 5.4 [User authorization: reads the live installation, updates it and restarts Home Assistant; offer a backup
  first] Note the current figures and the start-up time, update to 0.4.0 through the Marketplace and restart. Done before
  5.3, from the `main` branch, on the owner's go of 2026-12-26 to update without a backup. Verify:
  - the scenario "Start-up time (live check)";
  - every sensor becomes available, and month to date, year to date, rolling 12 months and the seasons match the
    figures from before, apart from the energy added since;
  - there are no log entries for the integration.

  Record the result in `private/installation.md`.
- [x] 5.5 [User authorization: reloads the live entry] Download the diagnostics after the restart and again after a
  reload, and compare the read durations of the first update. Record in `private/installation.md` how much was waiting
  for the recorder, and whether a cache on disk or fewer small reads would be worth a follow-up.
