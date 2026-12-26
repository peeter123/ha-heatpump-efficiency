# How the efficiency is calculated

This page is for anyone who wants to know exactly what a figure means, why a sensor is unknown or unavailable, and
where a period starts and ends. The [README](../README.md) has the setup and the sensors. The code behind this page
is in `custom_components/heatpump_efficiency/`; the sections name the functions that the diagrams are drawn from.

## The efficiency as a ratio of energy changes

For a period, the efficiency is the sum of the change of the mapped output (heat) statistics divided by the sum of the
change of the mapped electrical statistics over that period. All energies are in kWh.

- 180.0 kWh of heat from 50.0 kWh of electricity is an efficiency of 3.60.
- Several output statistics (for example for Overall) are summed first.
- The result has 2 decimals.

The efficiency is not a time average. A day whose hot water output rose by 8.91 kWh and electricity by 2.86 kWh has
an efficiency of 3.12, even if a live COP sensor averaged 4.0 over that day.

## The 0.1 kWh rule

When the electrical change of a period is below 0.1 kWh, the efficiency is unknown, not a large number. The output
and electrical energies of the period are still shown as attributes.

## When a day starts

Home Assistant's hourly statistics start on whole UTC hours. A day therefore starts at the first whole UTC hour at or
after local midnight.

- In most time zones that is local midnight.
- In a time zone whose offset is not a whole number of hours, it is later. In Asia/Kolkata (UTC+05:30) a day starts
  at 00:30. Today, month to date, year to date and the rolling 12 months all start at 00:30 there, and until 00:30
  today is still the previous day.
- On a day whose local midnight does not exist (the clocks jump from 00:00 to 01:00), the day starts at its first
  existing hour.

No energy around midnight is missed or counted twice.

## Periods

Every period is in the Home Assistant time zone. It ends at the latest statistics (normally the last 5-minute
statistics, a few minutes ago) and starts at the start of a day:

- today starts on the current day;
- month to date starts on the 1st;
- year to date starts on 1 January;
- the rolling 12 months starts on the same calendar day one year earlier. When that day does not exist, it starts on
  the last day of that month, so for 29 February 2028 it starts on 28 February 2027.

On a daylight saving day the periods neither overlap nor leave a gap.

The daily series holds the last 31 days (today so far). The monthly series holds the last 24 calendar months (the
current month so far). Both are computed by the same rule as a period. A day or month with an unknown efficiency has
no point, not 0. Both series are limited to the mapped history like the periods (see
[The effective start](#the-effective-start)).

## The effective start

When the first statistics hour of a mapped output or electrical statistic lies after a period's start, the period
starts later. It starts at the first day start at or after the latest first statistics hour among the output and
electrical statistics of that service or Overall. This is the effective start.

- A history starting 13 November 2026 at 14:00 gives 14 November 2026 00:00, so no heat without matching electricity is
  counted.
- The sensor reports the effective start in its `period_start` attribute where it cuts the period.
- A defrost statistic never limits it (see [the defrost baseline](#defrost-history-never-limits-a-period)).
- When the limited period has not begun yet, the sensor is unknown until tomorrow. This is the case when the history
  starts today at 09:00.
- An output or electrical statistic can be so new that it has only 5-minute statistics and no hourly ones yet. Its
  service or Overall is then unknown until the first update of the next day reads its first statistics hour. It is
  never a figure from the other counters' whole history.
- A defrost statistic with only 5-minute statistics does not make its service unknown. Its heat is subtracted and
  the periods are flagged.
- When a backfill later extends the history, the periods are unknown until the older statistics have been read.
  Then they start at their usual start.

The periods diagram shows the periods for an example. Now is 28 November 2026 at 10:20, and the mapped history starts on
13 November 2026 at 14:00. The effective start is 14 November 2026 00:00, and every period starts at the later of its
natural start and the effective start.

- Today starts on 28 November, after the effective start, so it is not cut.
- Month to date would start on 1 November, which is before the effective start, so it starts on 14 November.
- Year to date (1 January 2026) and the rolling 12 months (28 November 2025) are cut to 14 November too.
- Every bar ends at the last common statistics, which the example draws at 10:20 (see
  [The end at the last common statistics](#the-end-at-the-last-common-statistics)).

```mermaid
gantt
    title Periods on 28 November 2026 at 10:20, history from 13 November 2026 at 14:00
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %d %b
    section History
    History starts :milestone, 2026-11-13 14:00, 0d
    Effective start :milestone, 2026-11-14 00:00, 0d
    section Periods
    Today :2026-11-28 00:00, 2026-11-28 10:20
    Month to date :2026-11-14 00:00, 2026-11-28 10:20
    Year to date :2026-11-14 00:00, 2026-11-28 10:20
    Rolling 12 months :2026-11-14 00:00, 2026-11-28 10:20
```

Drawn from `efficiency.effective_start` (the first day start at or after the latest first statistics hour),
`efficiency.period_ranges` (the later of the natural start and the effective start, per period) and
`efficiency.coverage_end` (the end).

## The end at the last common statistics

Every period of a service or Overall ends where the statistics of all its mapped counters end. That is the earliest
end of their last statistics, at most now.

- When one sensor goes offline, the other counters of that service are cut at the same instant. The electricity meter
  of Heating may have had no statistics since 08:20 while it is 10:20. Every period of Heating then ends at 08:20 for
  both counters, so no heat is counted without matching electricity.
- The other services are not affected.
- When a mapped statistic has no 5-minute statistics in the last 3 hours and none today, every period of its service
  or Overall is unknown until it reports again. For a service read hourly, the same holds for hourly statistics.
- The same holds when its last statistics end before today started.

## External statistics read hourly

A statistic imported by another integration (an external statistic) has only hourly statistics. A service or Overall
that uses one is read from hourly statistics, and its counters count up to the last hour for which all its statistics
have hourly statistics.

At 14:20, with hourly statistics up to 14:00, every period of that service or Overall ends at 14:00 for both
counters. The other services end at their last 5-minute statistics (14:15).

## Unknown or unavailable

A sensor shows no number in two different cases, and the difference matters for automations.

- **Unknown:** every read the sensor needs worked, and there is still no figure. The period has not begun, a mapped
  statistic has no data or is behind, a read did not cover the period yet, or the electricity is below 0.1 kWh.
- **Unavailable:** there is no result yet, because the first update after a load has not finished, or a statistics
  read that the value needs failed at its latest attempt. In the second case the sensor shows its figure again at the
  first update at which that read succeeds. An unavailable sensor has no attributes.

A figure is never computed from part of its period. A period is unknown rather than 0 in these cases:

- a statistics read it needs did not cover the whole period;
- a read was made before one of its mapped statistics had statistics up to the end of that read (such a read is tried
  again at every update);
- any of its mapped statistics has no statistics at all.

A legitimate 0.00 is still shown as 0.00.

Which reads a sensor needs:

- A period sensor needs the read of today's statistics of its service or Overall: 5-minute statistics, or hourly
  ones for a service read hourly. It also needs the reads of the completed days and months that its period uses.
- A failed read of completed months makes year to date and rolling 12 months unavailable, while today and month to
  date stay available.
- A failed read of today's statistics makes every period sensor of the services that read it unavailable.
- A service that reads hourly statistics but also maps a statistic with 5-minute statistics (Overall, for example) is
  unavailable too while the 5-minute read fails. This holds for the periods that use completed days or months read at
  that update. Its other periods stay available.
- A season sensor needs the same reads for a running season. For a finished season it needs the boundary reads, which
  are the running counters at the season's two boundaries, unless an earlier read of a boundary is kept.

Before the first reads:

- Every sensor is unavailable from the load of the entry until its first update has finished. That update runs in the
  background after the setup.
- Every sensor is unavailable until the statistics metadata has been read successfully once. The metadata tells which
  statistics are external and read hourly.
- Every sensor of a service is unavailable until, for that service, the first statistics hour of each of its mapped
  statistics has been read once.
- A later failure of either keeps the last good values and changes nothing. The metadata is read at every update, and
  a failed read after the first success keeps the metadata read before.

The series attributes `daily` and `monthly` of an available sensor can miss the points of a history read while it
fails, because availability follows the sensor's own value only.

The decision flowchart shows the decision for one period sensor, in the order the code applies it. A failed read wins
over every unknown reason. It is drawn from these functions:

- `sensor.EfficiencySensor.available` gives the unavailable case before the first result.
- `engine.compute` holds the metadata and first-hours gate.
- `engine.service_read_failed`, `engine.failed_sources` and `engine.ranges_read_failed` give the unavailable cases.
- `efficiency.period_ranges` and `efficiency.period_energy` give the unknown cases.
- `efficiency.ratio` and `efficiency.corrected_ratio` give the figure.

```mermaid
flowchart TD
    start(["One period sensor"]) --> loaded{"Has the first update after the load finished?"}
    loaded -->|no| unavailable
    loaded -->|yes| meta{"Metadata and first hours read at least once?"}
    meta -->|no| metafail{"Did that read fail?"}
    metafail -->|yes| unavailable(["unavailable"])
    metafail -->|no| unknown(["unknown"])
    meta -->|yes| failed{"Did a read the period needs fail?"}
    failed -->|yes| unavailable
    failed -->|no| begun{"Has the period begun, and do the last common statistics reach today?"}
    begun -->|no| unknown
    begun -->|yes| energies{"Are output and electrical energies known?"}
    energies -->|no| unknown
    energies -->|yes| electrical{"Is the electricity below 0.1 kWh?"}
    electrical -->|yes| unknown
    electrical -->|no| defrost{"Does the service have a defrost statistic?"}
    defrost -->|no| figure(["figure: output / electricity"])
    defrost -->|yes| corrected{"Is the defrost energy known, and output minus defrost above 0?"}
    corrected -->|no| unknown
    corrected -->|yes| figure2(["figure: (output - defrost) / electricity"])
```

## The defrost correction and its baseline

When a defrost heat statistic is mapped for Heating or Hot water, the heat a defrost takes from the circuit is not
useful heat. The efficiency of that service is then (output - defrost heat) / electricity, all in kWh.

- 36.8 kWh of heat with 1.84 kWh of defrost heat from 9.2 kWh of electricity is 3.80 instead of 4.00.
- Overall subtracts the defrost heat of both sections: (50.0 - (2.0 + 0.5)) / 12.5 is 3.80.
- Cooling is never corrected.
- A defrost statistic of a service that is not configured corrects only Overall.
- Without a defrost statistic nothing changes.
- The same correction applies to periods, the daily and monthly series and seasons.
- The `output_energy` attribute stays the measured output.

### Defrost history never limits a period

A defrost statistic never moves the effective start of its service or Overall. Year to date on 22 November 2026 still
starts on 1 January 2026 when the first statistics hour of the defrost statistic is 18 November 2026 at 10:00.

A defrost statistic counts from the end of its first statistics hour. Its running sum at that point, the first sum, is
its baseline.

- Before that point it counts as 0 kWh, whatever its first sum is.
- The energy of the first hour itself is not counted.
- An external or imported counter that does not start at 0 is therefore handled. A counter whose first sum is
  500.0 kWh and that has counted 2.0 kWh more by the end of that day gives 2.0 kWh of defrost heat for that day, not
  502.0. Month to date and year to date subtract 2.0 kWh for it.

Periods, points and seasons that start before the end of that first hour are uncorrected for the earlier part. They
are flagged:

- `defrost_since` is the end of the first hour (18 November 2026 11:00) on a period that starts before it.
- `defrost_partial` marks such a daily, monthly or season point. The daily point of 18 November is marked, and the
  one of 19 November is not.
- A finished season before the defrost statistic has 0.0 kWh of defrost heat and the same efficiency as without
  correction.
- A finished season that spans its start counts from the baseline. A first sum of 500.0 kWh on 15 November 2025 at
  10:00 and 520.0 kWh at the end of the season give 20.0 kWh.

A defrost statistic that has only 5-minute statistics yet counts as starting now, from 0. Every period and point is
flagged until the next day's first update reads its first hour and baseline. From then on the energy of that first
hour is no longer counted, so that day's defrost figure can drop slightly.

A service that is read hourly (an external statistic among its statistics) has no hourly statistics of a newly mapped
defrost statistic until Home Assistant has compiled its first hour. Its figures are unknown for at most about an
hour.

### Unknown, never a fallback

A corrected efficiency is unknown, never the uncorrected figure, when the defrost energy of the period is unknown.
That is the case when the defrost statistic is missing or has no statistics, or a read did not cover it yet.

- The defrost statistics count as mapped statistics of their service for the rules above. A defrost statistic that is
  behind or offline ends every period of its service at its last statistics. An external one makes the service read
  hourly. A history read made before it had caught up is read again.
- The uncorrected efficiency stays available as an attribute wherever the output and electrical energies are known.
- A corrected output of 0 or less (output minus defrost heat) is unknown too, with the defrost energy still shown.

### The 0.1 kWh rule stays on electricity

The corrected efficiency is unknown when the electrical energy is below 0.1 kWh, so 0.05 kWh is unknown. A small
corrected output above 0 is a real figure. With 1.0 kWh of output and 0.8 kWh of defrost heat over 0.5 kWh of
electricity, the efficiency is (1.0 - 0.8) / 0.5 = 0.40.

### Valid per day or longer

The defrost heat is counted when the defrost happens, while the reheating after it is counted over the following
hours. A figure for a short period can therefore dip right after a defrost. The correction is meant for a day or
longer, and there is no hourly figure.

## Seasons

A season runs from the start of its start day to the end of its end day, as statistics days in the Home Assistant
time zone. It recurs every year.

- The heating season is used for Heating and Overall, and the cooling season for Cooling. Hot water has none.
- With the default northern heating season from 1 October to 30 April, the season that starts on 1 October 2026 ends
  at the start of 1 May 2027.
- A season whose start is later in the year than its end crosses the new year.
- The cooling season from 1 June to 30 September of 2026 covers 1 June 2026 00:00 up to 1 October 2026 00:00.
- An end on 28 February includes 29 February in a leap year.

A season is a period. Its efficiency follows the rules above:

- It is a ratio of energy changes: 9000.0 kWh of heat from 2500.0 kWh of electricity is 3.60.
- The 0.1 kWh rule applies.
- Its start is limited to the mapped history. When the heating season started on 1 October 2026 and the history
  starts on 13 November 2026 at 14:00, the season is computed from 14 November 2026 00:00 and is not complete.
- While a season runs, it ends at the last common statistics, like year to date, and is never a partial figure.
- A season with an unknown efficiency keeps its place in the history with the efficiency null and its energies shown.

### The state between seasons

While a season runs, the season figure is that season so far. On 15 January 2027 it covers 1 October 2026 to now.
Between seasons it is the last finished season. On 15 July 2027 it covers 1 October 2026 to 30 April 2027.

The figure is unknown while no season has begun within the mapped history. Cooling statistics that start on
13 November 2026 give no cooling season before 1 June 2027.

The history lists every season from the one that contains the start of the mapped history up to the current or last
one, oldest first. Statistics that start on 1 September 2023, on 15 January 2027 and with the default heating season
give the seasons starting 1 October 2023, 2024, 2025 and 2026.

### Season sensor states

The Heating, Overall and Cooling season sensors show the season figure by these rules.

- The state is unknown before the first season has begun within the mapped history. It is also unknown when the
  efficiency of the season is unknown, or when the entry has no valid season dates.
- The state is unavailable until the first update after a load has finished, and while a read that the shown season
  needs has failed (see [Unknown or unavailable](#unknown-or-unavailable)).
- The sensor has no attributes when no season has begun, when the entry has no valid season dates, or while it is
  unavailable.
- A season that has begun but whose efficiency is unknown keeps its attributes, with its efficiency null in `seasons`.
- With a dead mapped statistic (no current rows), the sensor keeps its attributes and `seasons`. Seasons not yet read
  show null figures. Finished seasons read earlier keep their figures until the entry is reloaded.

The season sensor state diagram shows these states.

- After a load the sensor is unavailable until the first update has finished. It then goes to running or between
  seasons when the mapped history already holds a season, and to unknown before the first season otherwise.
- It stays unavailable when the metadata or the first hours cannot be read before their first success. A season that
  has not begun needs no other read, so it never becomes unavailable for a failed read of its own.
- A running or finished season becomes unavailable when a read it needs fails.

The season sensor state diagram is drawn from these functions:

- `seasons.seasons_since` decides which seasons exist and whether the last one has ended.
- `seasons.season_points` builds the points of `seasons`.
- `engine._season_result` gives the shown season, the empty result when no season has begun, and the unavailable flag.
- `engine._service_season` sets that flag through `engine.ranges_read_failed` and `engine.boundary_read_failed`.
- `engine.compute` calls `engine.service_read_failed` and passes the flag to `engine._unknown_result`, before the first
  metadata or first-hours read.
- `sensor_model.season_attributes` and `sensor.SeasonEfficiencySensor` give the attributes and the availability,
  which before the first result comes from `sensor.EfficiencySensor.available`.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading : Loading - no result yet, unavailable, no attributes
    Before : Before the first season - unknown, no attributes
    Running : A season runs - the season so far
    Between : Between seasons - the last finished season
    Unavailable : Unavailable - a needed read failed, no attributes
    Before --> Running : the first season begins in the mapped history
    Running --> Between : the season ends
    Between --> Running : the next season begins
    Loading --> Before : first update, no season has begun
    Loading --> Running : first update, a season runs
    Loading --> Between : first update, between seasons
    Loading --> Unavailable : the metadata or first hours read fails before its first success
    Running --> Unavailable : a needed read fails
    Between --> Unavailable : a needed read fails
    Unavailable --> Before : the read works again, no season has begun
    Unavailable --> Running : the read works again, a season runs
    Unavailable --> Between : the read works again, between seasons
```

A running or finished season can also have an unknown efficiency. The state is then unknown and the attributes stay,
which the diagram does not draw.

### Season flags

- `complete` is true when the start of the season is not cut by the start of the mapped history.
- `ended` is true when the season is over, which means its end is at or before the start of today.
- `estimated` is true when its covered start lies before the measured-since date of its service, by the rule of
  [Estimated marks](#estimated-marks).

### Finished seasons are read once from the counters

A finished season equals the sum of its days exactly. It is computed as the running counter of each statistic at the end
minus the counter at the start (the covered start, where the history cuts the season), summed per side. A history of
many years therefore costs a few small reads once, not a long read of days at every update. The first update after a
season ends reports it as ended with the whole season, with no hour missed or counted twice. The read and its cache are
in [Boundary reads of finished seasons](architecture.md#boundary-reads-of-finished-seasons) and [The
cache](architecture.md#the-cache).

## Estimated marks

When you give a measured-since date for a service or Overall, each daily or monthly point and each period sensor
whose covered start lies before the start of that date is marked as including estimated history. Without a date,
nothing is marked.

The covered start is the start of the day, month or period, or the effective start where that cuts it. With
measurements since 13 November 2026, the point for November 2026 and all earlier points are estimated, and
December 2026 is not. When the effective start is also 13 November 2026, the November 2026 point and year to date
start on that day and are not estimated.
