# Design: speed-up-startup

## Context

See proposal.md for the motivation. ha-core below is Home Assistant Core at tag 2026.11.2.

- `__init__.async_setup_entry` awaits `async_config_entry_first_refresh`. The time in `async_setup_entry` is what
  the startup details count (ha-core: `config_entries.py` `ConfigEntry`, `async_start_setup` around
  `component.async_setup_entry`).
- The recorder stores no day or month rows. `_statistics_during_period_with_session` (ha-core:
  `components/recorder/statistics.py`) streams the hourly rows of the window and reduces them in Python, so the cost
  of a `day` or `month` read is the number of hours in its window.
- With a season configured, the first update of a load makes three reads of nearly the whole history: the `month`
  read of the first hours, the `month` table and the `day` table. The day table has one contiguous window
  (`efficiency.history_windows`), from the partial month at the start of the rolling 12 months or of the history up
  to yesterday, although only the days at both ends are used.
- Example (derived: hours x statistics), for 9 output and electrical statistics with 13 months of history: about
  86,000 rows for each of the three reads. After this change about 86,000 for the first and about 9,000 for the days.

How much of the start-up time is reading and how much is waiting for a busy recorder has not been measured. D1 does
not depend on it; D4 makes it visible.

## Goals / Non-Goals

**Goals:**

- The setup makes no statistics read.
- One pass over the whole history per load.
- The results stay equal, value for value, including unknown and unavailable.

**Non-Goals:**

- State kept across a reload or a restart.
- Parallel reads. They would compete with other integrations for the recorder's executor during start-up.

## Decisions

### D1. The first update is a background task of the entry

`async_setup_entry` creates the coordinator, sets `entry.runtime_data`, registers the 5-minute tracker, forwards the
platforms and then calls
`entry.async_create_background_task(hass, coordinator.async_refresh(), <name>)`.

- **Not waited for, and cancelled on unload.** ha-core: `config_entries.py`
  `ConfigEntry.async_create_background_task` ("Will not block startup") and `_async_process_on_unload`, which cancels
  the background tasks. `async_create_task` is not used: start-up waits for those tasks.
- **Never two updates at once.** `async_refresh` holds the lock of the coordinator's debouncer (ha-core:
  `helpers/update_coordinator.py` `DataUpdateCoordinator.async_refresh`), and the tracker calls the same method. An
  update takes its `now` after it has the lock, so a waiting update is not computed for an old time.
- **Cancelling is safe.** The engine catches `Exception`, which does not include `CancelledError`. A read already
  running on the recorder's executor finishes and its result is dropped. A reload makes a new coordinator with an
  empty `EngineState`, so a half-filled cache is never used again.
- **After the platforms**, so a figure never arrives before the sensors exist.
- **An unexpected error** no longer makes Home Assistant retry the setup (`ConfigEntryNotReady`). The coordinator logs
  it, the sensors are unavailable, and the next 5-minute update tries again. Failed reads never took that path: the
  engine turns them into results. The `test-before-setup` exemption in `quality_scale.yaml` holds unchanged.

Alternative: keep the awaited refresh and only make it faster. Rejected: the setup time would still grow with the
history and with the load on the recorder.

### D2. No result means unavailable

`EfficiencySensor.available` also requires `coordinator.data is not None`. Without it a sensor would be unknown while
loading: `last_update_success` starts as True and `data` as None (ha-core: `helpers/update_coordinator.py`
`DataUpdateCoordinator.__init__`). `SeasonEfficiencySensor` inherits it. The repair issues are planned inside the
update (`issues.async_update_issues`), so none is created or deleted before the first result.

### D3. The first-hours read also gives the month table

`read_first_hours` returns its `month` rows and the window they were read for, next to the first hours. When
`cache_actions` asks for the `month` table, a pure function in `engine.py` builds it from them instead of a new read.

- **Inputs:** per group (output and electrical, defrost) the rows and the window of that read, and the needed month
  window. The coverage of the table comes from this update's `last_row_ends`, as for a separate read.
- **Condition:** the month read of every group succeeded and its window contains the needed month window. Otherwise
  the table is read as before. That is the case at the first update of a month with a season, when the first-hours
  read is bounded to the oldest months.
- **Same rows.** Rows whose key lies before the needed window are dropped. The row of the running month stays, as a
  separate read returns it too (ha-core: `_statistics_during_period_with_session` moves the end to the end of the
  month). A row's `change` is its sum minus the previous sum, or minus the last sum before the window for the first
  row (`_augment_result_with_change`), so it does not depend on where the read started.
- **Order of the reads.** The recent tables (`5minute`, `hour`) are read before the first hours instead of after them.
  A history read only covers a statistic by last row ends that were read earlier in the update
  (`efficiency.coverage`). With the old order, hours compiled between the two reads could mark a month as covered
  whose last hours were missing. The recent windows depend only on `now` and the metadata, not on the first hours.

Alternative: find the first hours with a cheaper read. Rejected: no public recorder function returns the first row's
time (proposal.md, Tools checked).

### D4. The day table has several windows

`history_windows` returns a tuple of disjoint, sorted windows per table instead of their union: the ranges of a table
are sorted, and ranges that overlap or touch are joined. `TableRead.window` becomes `windows`.

- **Reads:** `_read_table` makes one read per window and joins the rows per statistic. All of them must succeed;
  otherwise the table is a failed read, as before.
- **No duplicate days.** Home Assistant adds the day after the end of a `day` read. Rows whose key lies at or after the
  end of their own window are dropped, except for the last window, whose running day is kept as before.
- **Checks:** `period_energy` and `cache_actions` accept a range or a needed window that lies inside one of the cached
  windows. `coverage` uses the end of the last window.
- **Baselines:** `TableRead.changes` corrects the row that holds a defrost statistic's first hour only when the range
  contains that hour. That range lies inside one window, so the row is there.
- **Number of reads:** the month, hour and 5-minute tables keep one window. The day table gets one window for the
  recent days and at most one per partial month: the start of the rolling 12 months, of each service's history and of
  a running season.

Alternative: a separate cached table for the old days. Rejected: every rule that names the day table would need a
second source.

### D5. Durations are measured around the reader

A wrapper in `engine.py` implements the `Reader` protocol, passes every call on and records the table, the window, the
number of statistics and rows, the duration and whether it failed. `async_update` wraps its reader with it, so every
read is included without changes at the call sites.

- **Clock:** `time.perf_counter`, passed in so that tests control it. A duration includes the wait for the recorder's
  executor. Comparing a reload with a restart shows that wait.
- **State:** `EngineState` keeps the first and the latest update. The record is stored when the update starts, so
  diagnostics during the first update show the reads so far.
- **Output:** `diagnostics_data` adds `timings` with `first_update` and `last_update`. There is no new log line: the
  coordinator already logs the total at debug level.

## Risks / Trade-offs

- [Automations that run when Home Assistant has started find the sensors unavailable] -> The README says so. After a
  restart the sensors were unavailable during the setup before, too; now Home Assistant no longer waits for them.
- [The background reads still compete with other integrations for the recorder] -> About a third of the rows, one read
  at a time.
- [Tests in `tests_ha/` pass or fail by timing, because `async_block_till_done` does not wait for background tasks] ->
  The shared helpers wait for them explicitly, and the tests of the loading state hold the reader with an event.
- [Shared and split reads could give another figure in a rare case] -> A test compares every result with the one from
  separate, contiguous reads, over several dates, time zones and mappings.
- [A first-hours read that fails and succeeds later the same day can add a day window between the cached ones, so the
  whole day table is read once more; if that read fails too, the figures that need completed days are unavailable for
  that update] -> Accepted: rare, and the read is retried at every update.
- [Many services with different history starts give more day reads] -> One short read each, bounded by the number of
  services.

## Migration Plan

No stored data changes, so there is no migration. Live steps are in the last task group. Rollback: install 0.3.1 and
restart.
