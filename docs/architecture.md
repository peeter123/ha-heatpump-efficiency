# How the integration works

This page is for anyone who reads or changes the code. The [README](../README.md) has the setup and the sensors,
and [How the efficiency is calculated](calculation.md) has the rules behind every figure. The code is in
`custom_components/heatpump_efficiency/`. Each diagram on this page names the functions it is drawn from, and the
text says everything the diagram shows.

## Modules

The integration is a pure core with thin glue around it.

- A glue module imports Home Assistant. It connects the core to Home Assistant and holds no calculation rules.
- A pure module imports the standard library and its pure siblings only. Its tests run without Home Assistant.

| Module             | Kind | What it does                                                                         |
| ------------------ | ---- | ------------------------------------------------------------------------------------ |
| `__init__.py`      | glue | Sets up and unloads an entry, starts the first update and the timer, migrates.       |
| `config_flow.py`   | glue | Shows the setup and options forms and runs the validation of the pure core.          |
| `const.py`         | glue | Holds the domain and the platform list, importing `homeassistant.const.Platform`.    |
| `coordinator.py`   | glue | Reads the recorder for the engine, runs one update and holds its result.             |
| `sensor.py`        | glue | Creates the period and season sensors from the result of the coordinator.            |
| `issues.py`        | glue | Applies the repair issue plan to the Home Assistant issue registry.                  |
| `diagnostics.py`   | glue | Returns the options and the state of the engine as diagnostics data.                 |
| `engine.py`        | pure | Runs one update: decides and makes the reads, keeps the cache, computes the results. |
| `efficiency.py`    | pure | Holds the arithmetic: periods, windows, the ratio, cache decisions and health.       |
| `seasons.py`       | pure | Holds the season arithmetic: default dates, seasons, boundaries and points.          |
| `validation.py`    | pure | Normalizes and validates the mapping and migrates the options of old entries.        |
| `sensor_model.py`  | pure | Describes the sensors of an entry: keys, units, attributes and stale ones.           |
| `repairs_model.py` | pure | Plans which repair issues to create and delete.                                      |

## Pure core and thin glue

The import graph shows which module imports which. An arrow points from the importing module to the module it imports.
It is drawn from the `from .` imports of the package, in `__init__`, `config_flow`, `coordinator`, `diagnostics`,
`engine`, `issues`, `repairs_model`, `seasons`, `sensor` and `sensor_model`.

- No pure module imports a glue module, so the core runs and is tested without Home Assistant.
- `efficiency.py` imports nothing from the package, and `validation.py` imports nothing either.
- `const.py` imports Home Assistant only for `homeassistant.const.Platform`, so by its imports it is glue. No pure
  module imports it.

```mermaid
flowchart TD
    subgraph Glue["Glue: imports Home Assistant"]
        init["__init__.py"]
        config_flow["config_flow.py"]
        const["const.py"]
        coordinator["coordinator.py"]
        sensor["sensor.py"]
        issues["issues.py"]
        diagnostics["diagnostics.py"]
    end
    subgraph Pure["Pure core: standard library only"]
        engine["engine.py"]
        efficiency["efficiency.py"]
        seasons["seasons.py"]
        validation["validation.py"]
        sensor_model["sensor_model.py"]
        repairs_model["repairs_model.py"]
    end
    init --> const
    init --> coordinator
    init --> seasons
    init --> validation
    config_flow --> sensor_model
    config_flow --> const
    config_flow --> seasons
    config_flow --> validation
    coordinator --> efficiency
    coordinator --> const
    coordinator --> engine
    coordinator --> issues
    coordinator --> validation
    diagnostics --> coordinator
    diagnostics --> engine
    diagnostics --> seasons
    diagnostics --> validation
    issues --> efficiency
    issues --> engine
    issues --> repairs_model
    issues --> const
    sensor --> efficiency
    sensor --> const
    sensor --> coordinator
    sensor --> engine
    sensor --> sensor_model
    engine --> efficiency
    engine --> seasons
    engine --> validation
    repairs_model --> efficiency
    seasons --> efficiency
    sensor_model --> efficiency
    sensor_model --> validation
```

## Data flow

The data flow shows how statistics become sensors. It is drawn from `coordinator.RecorderReader`,
`engine.async_update`, `sensor.py`, `issues.async_update_issues` and `diagnostics.async_get_config_entry_diagnostics`.

- `coordinator.RecorderReader` reads from the recorder. `read` runs on the recorder's executor. `metadata` calls
  `async_list_statistic_ids`, which Home Assistant serves from memory on the event loop as a rule.
- `engine.async_update` is the only code that decides which reads to make during an update. It keeps what it read in the
  cache (`engine.EngineState`) and returns the results (`engine.EngineResult`).
- `engine.async_update` reads through `engine.TimingReader`, which records every statistics read with its table,
  window, number of statistics and rows, duration and whether it failed. The metadata read is not listed. The cache
  keeps the records of the first and the latest update. A duration includes the wait for the recorder.
- The coordinator holds the result. The sensors in `sensor.py` show it.
- `issues.py` reads the result and the cache to plan the repair issues.
- `diagnostics.py` reads the cache and the result.

```mermaid
flowchart LR
    recorder["Recorder statistics"]
    reader["coordinator.RecorderReader"]
    update["engine.async_update"]
    cache["EngineState: the cache"]
    results["EngineResult: the results"]
    sensors["sensor.py: the sensors"]
    repairs["issues.py: repair issues"]
    diag["diagnostics.py: diagnostics"]
    recorder --> reader
    reader --> update
    update --> cache
    update --> results
    results --> sensors
    results --> repairs
    cache --> repairs
    results --> diag
    cache --> diag
```

## The read schedule

`__init__.async_setup_entry` registers `coordinator.async_refresh_at` with `async_track_utc_time_change`, sets up
the sensors and then starts `coordinator.async_refresh` as a background task of the entry. The sensors therefore
update:

- every 5 minutes at second 30, for example at 12:05:30;
- once right after the integration loads or reloads.

The setup reads no statistics. Home Assistant does not wait for the background task, and unloading the entry cancels
it. `async_refresh` holds a lock, so a 5-minute update that is due during the first update starts after it. Until the
first update has finished the coordinator has no data, and every sensor is unavailable. An unexpected error in that
update is logged by the coordinator, and the next 5-minute update tries again.

Home Assistant compiles the 5-minute statistics at second 10 of every fifth minute, so an update runs 20 seconds
after the compilation. Each update reads today's 5-minute statistics. A value is therefore at most about one
5-minute period old.

The coordinator has no polling interval of its own. A failed read never raises `UpdateFailed`.

- The engine turns the failure into a result that is marked as a failed read.
- The failure is logged once at info level when it appears or changes, and once when it clears.
- What the sensors show then is in [Unknown or unavailable](calculation.md#unknown-or-unavailable).

Where every period ends is in
[The end at the last common statistics](calculation.md#the-end-at-the-last-common-statistics). What an external
statistic does to that is in [External statistics read hourly](calculation.md#external-statistics-read-hourly).

### One update

The sequence diagram of one update shows one update in the order of the code. It is drawn from
`__init__.async_setup_entry`, `coordinator.async_refresh_at`, `coordinator._async_update_data`, `engine.async_update`
with `engine._refresh_metadata`, `engine._refresh_first_hours`, `engine._read_table` and `engine._refresh_boundaries`,
`efficiency.cache_actions`, `engine.compute` and `issues.async_update_issues`.

1. The background task of `async_setup_entry` calls `async_refresh` once after the load, and the timer calls
   `async_refresh_at`, which does the same. Either way the coordinator calls `_async_update_data`.
2. `engine.async_update` returns an empty result at once when no service is configured.
3. `_refresh_metadata` reads the metadata at every update. The metadata decides which statistics are hourly only,
   through `efficiency.hourly_only`, and so which tables are needed.
4. `cache_actions` decides which reads this update needs.
5. `_read_table` reads the `5minute` and `hour` tables, each only when `cache_actions` asks for it.
6. When `cache_actions` asks for the first hours, `_refresh_first_hours` reads them, the needed windows are computed
   again from the new effective starts, and `cache_actions` runs a second time.
7. `_read_table` caches the `month` and `day` tables that `cache_actions` asks for. A history table covers a
   statistic only by a last row that the recent tables, read earlier, show. The `month` table is built by
   `engine.month_table_rows` from the rows of step 6 without another read, when the month reads of the first hours all
   succeeded and contain its window.
8. `_refresh_boundaries` reads the boundaries of seasons, once the metadata has been read successfully.
9. `compute` builds the result from the cache.
10. The coordinator logs the read errors that changed, then calls `async_update_issues`, which never raises.

```mermaid
sequenceDiagram
    participant Setup as async_setup_entry
    participant Timer as 5-minute timer
    participant Coord as coordinator
    participant Eng as engine.async_update
    participant Eff as efficiency.cache_actions
    participant Rdr as RecorderReader
    participant Iss as issues
    alt first update after a load
        Setup->>Coord: async_refresh, in a background task
    else every 5 minutes at second 30
        Timer->>Coord: async_refresh_at
    end
    Coord->>Coord: _async_update_data
    Coord->>Eng: async_update
    Eng->>Rdr: _refresh_metadata
    Eng->>Eff: cache_actions
    loop 5minute and hour
        Eng->>Rdr: _read_table, only when cache_actions asks
    end
    opt the first hours are due
        Eng->>Rdr: _refresh_first_hours
        Eng->>Eff: cache_actions again
    end
    loop month and day, only when cache_actions asks
        alt month, covered by the month rows of the first hours
            Eng->>Eng: month_table_rows
        else
            Eng->>Rdr: _read_table
        end
    end
    opt the metadata has been read once
        Eng->>Rdr: _refresh_boundaries
    end
    Eng->>Eng: compute
    Eng-->>Coord: EngineResult
    Coord->>Coord: log the read errors that changed
    Coord->>Iss: async_update_issues
```

## The cache

The engine caches completed history in `engine.EngineState`, so most updates read only today's 5-minute statistics.

- Completed months are cached when the integration loads and then once per month. They come from the month rows of the
  first hours when those cover them, so no second read is made. That is so at the load, and at the first update of a
  month without a season. With a season, a later first-hours read ends with the month of
  the latest first hour, so the first update of a month usually reads the completed months by themselves.
- Completed days are read once per day, at the first update after the day starts.
- The `day` table is read in parts, only around the days that are used: the last days, and the partial month at the start
  of the rolling 12 months, of the history of a service and of a running season. `efficiency.history_windows` gives one
  window per part, and parts that overlap or touch are one window. `engine._read_table` makes one read per window and
  joins the rows. When one of them fails, the whole table is a failed read. The other tables have one window.
- The first statistics hour of each mapped statistic is read once per day, with the baseline of a defrost statistic.
- The statistics metadata, which says which statistics exist, their units and whether they are external, is read at
  every update. Home Assistant usually serves it from memory.

`efficiency.cache_actions` decides which tables to read. A read is made again earlier than that when:

- a window it needs is no longer inside one of the cached ones, for example because the history of a statistic starts
  earlier;
- its last read failed;
- it did not cover every mapped statistic yet, because a statistic lagged.

Such a retry happens at every update until it succeeds. Reloading the entry clears the whole cache, so everything is
read again.

The running season is summed from the same cached months, days and today's statistics as year to date.

## Boundary reads of finished seasons

A finished season is not summed from days. [Finished seasons are read once from the
counters](calculation.md#finished-seasons-are-read-once-from-the-counters) gives the rule. This section describes
how the read and its cache work. `engine._refresh_boundaries` makes the reads that `engine.boundary_actions` asks
for.

A boundary is read:

- when the integration loads;
- when its season has just ended;
- once more at the first update of the following day;
- again when the first statistics hour of a mapped statistic moves.

What a failed or missing read does:

- A failed read is tried again at the next update.
- A read made before a statistic had statistics up to the boundary is tried again at the first update at which it has.
- A boundary whose statistic had no hourly statistics in the 31 days before it is not read again. That season stays
  unknown until the first statistics hour moves or the entry is reloaded.
- A missing reading makes only the seasons that need that boundary unknown.
- A failed boundary read makes the season sensor unavailable while the shown season needs that boundary and no earlier
  read of it is kept.
- When the read of the following day fails, the figure read before is kept and the sensor stays available.
- While the read of the recent statistics fails, a boundary is not read when one of the statistics it needs takes
  its last statistics time from that read. That is the `5minute` read for recorder statistics and the `hour` read for
  external ones, because the readings need the last statistics times. The boundary counts as a failed read, so kept
  readings stay and a boundary that was never read is unavailable. It is read at the first update at which that
  read works again.

Ten updates in a day therefore read no finished season more than once.

## After a statistics backfill

When you import or repair older statistics, the first statistics hour of a mapped statistic moves earlier. What
happens next depends on the backfill.

- A backfill that moves a first statistics hour is noticed by itself. The refresh of the first hours at the first
  update after midnight sees the new hour, and the boundaries are read again.
- A backfill that rewrites the counters without moving a first statistics hour is not noticed by the cached finished
  seasons. Reload the entry after it, so they are read again.
- A backfill that changes the first sum of a defrost statistic without moving its first hour is only partly noticed.
  The baseline of the defrost statistic is read again at the daily refresh, but finished seasons keep their cached
  readings until the entry is reloaded.

To see a change at once, reload the entry. The README says [when to reload](../README.md#after-a-statistics-backfill).

## Setup validation order

`validation.validate` checks each section of the form and shows an error on the section for its first problem only. The
first problem is the first code of `validation.ERROR_PRIORITY` that applies to the section. The validation flowchart is
drawn from `validation.validate` and `validation.ERROR_PRIORITY`. The order is:

1. a statistic that does not exist in the recorder (`statistic_missing`);
2. a statistic that is not an energy statistic (`statistic_not_energy`);
3. a statistic without a running sum (`statistic_no_sum`);
4. electricity missing (`electricity_missing`);
5. output missing (`output_missing`);
6. a defrost statistic mapped twice (`defrost_duplicate`);
7. a defrost statistic that corrects nothing (`defrost_unused`).

A defrost-only section gets neither the electricity nor the output error. The checks of the form name, of a form
with nothing mapped and of the season dates are outside this order. The README explains the errors from the point of
view of the form, under [Choosing statistics](../README.md#choosing-statistics).

```mermaid
flowchart TD
    start["A configured section"]
    c1{"statistic_missing?"}
    c2{"statistic_not_energy?"}
    c3{"statistic_no_sum?"}
    c4{"electricity_missing?"}
    c5{"output_missing?"}
    c6{"defrost_duplicate?"}
    c7{"defrost_unused?"}
    shown["Show this error on the section and stop"]
    clean["No error on the section"]
    start --> c1
    c1 -- yes --> shown
    c1 -- no --> c2
    c2 -- yes --> shown
    c2 -- no --> c3
    c3 -- yes --> shown
    c3 -- no --> c4
    c4 -- yes --> shown
    c4 -- no --> c5
    c5 -- yes --> shown
    c5 -- no --> c6
    c6 -- yes --> shown
    c6 -- no --> c7
    c7 -- yes --> shown
    c7 -- no --> clean
```

## Config entry versions and migrations

A config entry has version 1 and a minor version. New entries get minor version 4, which
`config_flow.HeatPumpEfficiencyConfigFlow.MINOR_VERSION` sets. Home Assistant calls `__init__.async_migrate_entry` when
the stored version of an entry differs. The function takes an entry from minor version 1, 2 or 3 to 4 in one step and
stores the result once, without a reload.

- Minor 2 adds the season dates. `validation.with_default_seasons` adds the defaults of
  `seasons.default_seasons` for the latitude of Home Assistant, only when the entry has none.
- Minor 3 moves the planned defrost slot into the Heating field. `validation.with_defrost_moved` does it.
- Minor 4 drops the planned section. `validation.without_planned` does it, after the defrost step, because the
  defrost step reads the planned section first.

Each step keeps every other key as it is, and a step that finds nothing to change leaves the options equal.

**Entries from earlier versions.** These rules apply to an entry that a newer version loads for the first time.

- An entry created before the season dates existed gets the defaults for the latitude once, when it is first loaded
  by a version that has them. Its mapping does not change. The defaults are stored, so moving the home location later
  does not move the seasons.
- An entry created while a separate slot held a defrost heat statistic has that statistic moved once into the
  defrost field of the Heating section, when it is first loaded by a version that has the field. Every other mapped
  value stays as it is. The Heating figures are then corrected from the first update after the entry loads.
- If Heating is not configured, the moved statistic corrects only Overall.
- If neither Heating nor Overall is configured, the moved statistic corrects nothing. Configure then shows the
  "the defrost heat statistics of this section correct nothing" error on the next save.
- A slot value that is also an output or electrical statistic of the entry is dropped instead of moved, because it
  would subtract a statistic that service already counts.
- A price source stored by an earlier version, which nothing ever used, is dropped once when the entry is first
  loaded by this version.
