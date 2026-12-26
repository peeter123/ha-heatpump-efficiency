# Spec Delta

## ADDED Requirements

### Requirement: Start-up not delayed
Setting up an entry SHALL finish without waiting for any read of the statistics. The first update SHALL start right
after the setup and run in the background, and it SHALL never run at the same time as another update of the entry.
Unloading the entry SHALL stop it.

#### Scenario: Setup while the recorder is slow
- **WHEN** an entry is set up while the first statistics read has not returned
- **THEN** the entry is loaded and its sensors exist, and once the read returns the sensors show their figures
  without another update

#### Scenario: Five-minute update during the first update
- **WHEN** a 5-minute update is due while the first update is still running
- **THEN** it starts only after the first update has finished

#### Scenario: Unloaded during the first update
- **WHEN** the entry is unloaded while the first update is still running
- **THEN** the entry unloads, and no sensor state is written and no repair issue is created afterwards

#### Scenario: Start-up time (live check)
- **WHEN** Home Assistant restarts on the live installation with this version
- **THEN** its startup details show less than 1 second for the integration

### Requirement: Unavailable until the first result
Every sensor of an entry, period and season sensors alike, SHALL be unavailable from its setup until the first
update has finished, and never unknown because of a result that is not there yet.

#### Scenario: Before the first result
- **WHEN** the entry has been set up and the first update is still running
- **THEN** every sensor of the entry is unavailable

#### Scenario: Unknown after the first result
- **WHEN** the first update has finished with every read successful and a period has not begun
- **THEN** that period's sensor changes from unavailable to unknown

### Requirement: History read without duplicates
An update SHALL NOT read the completed months separately when its read of the first statistics hours already covers
them, and SHALL read completed days only for the parts of the history whose days a figure uses. Every figure SHALL
equal the one computed from separate reads of the whole range.

#### Scenario: First update after a load
- **WHEN** an entry with a heating season and 13 months of statistics is loaded
- **THEN** the first update reads the whole history once, and no other read covers more than two months

#### Scenario: Days a year apart
- **WHEN** it is 26 December 2026 and the statistics start on 23 November 2025 at 14:00
- **THEN** the completed days are read for the partial months of November and December 2025 and for the last 30 days,
  and not for January to October 2026

#### Scenario: Same figures
- **WHEN** the same synthetic statistics are read once with the shared and split reads and once with one read per
  table over its whole range
- **THEN** every period, series point and season is equal, also in a half-hour time zone and with a defrost statistic

#### Scenario: Month read of the first hours fails
- **WHEN** the read of the first statistics hours fails at the first update
- **THEN** the completed months are read separately at that update, and the first hours are read again at the next one

#### Scenario: One part of the days fails
- **WHEN** the read of one of the parts of the completed days fails
- **THEN** the sensors that need completed days are unavailable until all parts have been read, and no partial figure
  is shown

### Requirement: Read durations in the diagnostics
The diagnostics of an entry SHALL list, for the first update after the load and for the latest update, the total
duration and every statistics read with its table, its window, its number of statistics and rows, and its duration
in seconds. A failed read SHALL be listed too.

#### Scenario: Durations of the first update
- **WHEN** diagnostics are downloaded after ten updates
- **THEN** they list the reads of the first update and of the tenth, each with its duration and number of rows

#### Scenario: Diagnostics during the first update
- **WHEN** diagnostics are downloaded while the first update is still running
- **THEN** the download succeeds and lists the reads finished so far, without a total duration
