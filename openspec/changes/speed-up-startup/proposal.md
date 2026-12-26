# Proposal: speed-up-startup

## Why

Home Assistant waits for this integration at every start. The setup of an entry awaits the whole first read of the
statistics history, which took 16.7 s of a 27 s start on one installation with 13 months of history, the slowest
integration there. Most of that history is also read up to three times. Both get worse as the history grows.

## What Changes

- **Loading in the background.** The entry is set up and its sensors are created at once. The first read of the
  statistics runs afterwards, and Home Assistant does not wait for it.
- **Unavailable until the first result.** From the setup until the first update has finished, every sensor of the
  entry is unavailable, not unknown.
- **No history read twice.**
  - The completed months come from the read that finds the first statistics hours, when that read covers them.
  - The completed days are read only for the days that a figure uses, not for the whole year between them.
- **Read durations in the diagnostics.** They list every read of the first and of the latest update, with its
  duration and number of rows.
- **Release 0.4.0.**

No figure changes, and the mapping, the entity IDs and the stored options stay as they are.

What an owner can notice: Home Assistant can report that it has started while the sensors are still unavailable. An
automation that reads them at that moment has to allow for it.

The layout of the diagnostics changes: a table lists its read windows instead of one window.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `period-efficiency`: new requirements "Start-up not delayed", "Unavailable until the first result", "History read
  without duplicates" and "Read durations in the diagnostics". They hold for the season sensors too, as "Unavailable
  while a needed read fails" does.

## Tools checked

- **`ConfigEntry.async_create_background_task`** (ha-core: `homeassistant/config_entries.py`): used. Start-up does
  not wait for such a task, and unloading the entry cancels it.
- **`DataUpdateCoordinator.async_refresh`** (ha-core: `homeassistant/helpers/update_coordinator.py`): used for the
  first update. It holds a lock, so it never runs together with the 5-minute refresh.
- **`Store`** (ha-core: `homeassistant/helpers/storage.py`), a cache on disk: not used, see Out of scope.
- **`statistic_during_period`** (ha-core: `homeassistant/components/recorder/statistics.py`): not used. It finds the
  oldest row through an index, but does not return when that row starts. The function that does,
  `_first_statistic`, is private.

## Out of scope

- **A cache on disk.** Reloading the entry is the documented way to read everything again after a backfill. A stored
  cache could keep showing figures from before it. No follow-up change is planned; the read durations of this change
  show whether one is worth it.
- **Fewer small reads for the first hours.** Each statistic keeps its own day and hour read. No follow-up change is
  planned; the read durations show what they cost.
- **A new read schedule.** The 5-minute update and the daily and monthly refresh stay as they are.

## Impact

- **Code:** `__init__.py`, `sensor.py`, `engine.py` and `efficiency.py`; the version in `manifest.json` and a comment in
  `quality_scale.yaml`.
- **Tests:** `tests/test_engine.py`, `tests/test_efficiency.py`, `tests/test_seasons.py` and the version in
  `tests/test_integration_files.py`; in `tests_ha/` the shared helpers, which must wait for the background task, and the
  setup, sensor, diagnostics, coordinator, config flow and issues tests.
- **Docs:** `README.md`, `docs/architecture.md` and `docs/calculation.md`.
- **Work branch:** the change touches `custom_components/` and `tests_ha/`, so it is built on
  `change/speed-up-startup`.
- **Live installation:** touched only by the last group, each step with the owner's go: update to 0.4.0 and restart,
  then compare the start-up time and the figures. No change to the config entry or the dashboard.
