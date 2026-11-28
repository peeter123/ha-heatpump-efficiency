# Fact inventory: restructure-documentation

One line per paragraph, bullet and table of the old README (`git show 15128aa:README.md`), in README order. Each line
has a short label, its destination and a box. A box is ticked when the fact has moved to its destination. A fact is
`dropped` only when it is superseded or a duplicate, with the reason.

Destinations: `README#<section>`, `calculation`, `architecture`, `development`, `dropped: <reason>`.

## Heat Pump Efficiency (intro)

- [x] Intro: what the integration shows, ratio of energy changes from long-term statistics, never a COP average -> README#Heat Pump Efficiency
- [x] Universal: the owner maps their own statistics per service and Overall in the setup UI -> README#Heat Pump Efficiency
- [x] Read-only: never imports, adjusts or clears statistics, never calls services, never controls a heat pump -> README#Heat Pump Efficiency
- [x] No cost: efficiency only, no cost entities -> README#Heat Pump Efficiency
- [x] Screenshot of the sensors per service on the device page -> README#Heat Pump Efficiency
- [x] Screenshot caption: the author's own installation as an example, names follow the entry name -> README#Heat Pump Efficiency

## Status

- [x] Version 0.3.0, installable through the Marketplace from its GitHub link -> README#Status
- [x] Declares the Gold tier, with the record in quality_scale.yaml -> README#Status

## Use cases

- [x] Efficiency today, this month, this year and over 12 months, the way the meters count it -> README#Use cases
- [x] Efficiency per service and Overall separately; a cooling figure is not comparable with heating -> README#Use cases
- [x] Per day and per month in a chart, per season in a table -> README#Use cases
- [x] A measured seasonal factor next to the rated SCOP or SEER -> README#Use cases
- [x] The defrost correction when a defrost statistic exists -> README#Use cases

## Supported heat pumps

- [x] Any installation with energy statistics of heat delivered and electricity used, mapped by the owner -> README#Supported heat pumps
- [x] Not tied to a make or model, talks to no device, needs no cloud account -> README#Supported heat pumps
- [x] Statistics must be energy statistics with a running sum -> README#Supported heat pumps
- [x] No counters: not usable; power sensors can be integrated with the Integral helper -> README#Supported heat pumps
- [x] Pointer to the ecoGEO example mapping -> README#Supported heat pumps

## Installation

- [x] Requires Home Assistant 2026.11.0 or newer and the recorder -> README#Installation
- [x] Marketplace: add from link with the GitHub link, install, restart; HACS is the Marketplace -> README#Installation
- [x] Marketplace asks to connect GitHub first, and for the Type choose Integration -> README#Installation
- [x] Manual copy of the integration folder into custom_components, restart -> README#Installation
- [x] After the restart: add the integration and search for its name -> README#Installation

## Setup

- [x] One entry per heat pump; the form has a name and five sections, Heating and Overall expanded, the others collapsed; no YAML -> README#Setup
- [x] Name field: becomes the entry and device name -> README#Setup
- [x] The four service sections share three fields; Cooling has a unit, Heating and Hot water a defrost field -> README#Setup
- [x] An empty service is not configured and gets no sensors; at least one section is needed; Overall may use a whole-unit meter -> README#Setup
- [x] Output energy statistics: heat delivered (Cooling: heat removed), several are added -> README#Setup
- [x] Electrical energy statistics: several are added, required together with output -> README#Setup
- [x] Measured since: optional, only marks estimated history, not kept on an unconfigured service -> README#Setup
- [x] Cooling efficiency unit: W/W default or BTU/Wh with the factor 3.412142, Overall stays W/W, W/W not stored -> README#Setup
- [x] Defrost heat statistics: optional, Heating and Hot water, several added, corrects the service and Overall -> README#Setup
- [x] Defrost field alone does not configure the service but corrects Overall -> README#Setup
- [x] Where to map defrost: one circuit by a setting -> README#Setup
- [x] Where to map defrost: reverse-cycle unit, split counters or one counter under the dominant service -> README#Setup
- [x] Where to map defrost: a water-side heat meter already subtracts it, leave empty -> README#Setup
- [x] A statistic may be mapped only once; duplicates are rejected -> README#Setup
- [x] Entries from earlier versions: the old defrost slot is moved once into the Heating field -> architecture
- [x] Entries from earlier versions: check the moved statistic belongs under Heating -> README#Setup
- [x] Entries from earlier versions: effect when Heating or Overall is not configured, and the error on the next save -> architecture
- [x] Entries from earlier versions: a slot value that is also an output or electrical statistic is dropped -> architecture
- [x] Entries from earlier versions: a stored price source is dropped once -> architecture
- [x] Season dates: a collapsed section with month and day for both seasons -> README#Setup
- [x] Season date labels: Heating season starts, month and day -> README#Setup
- [x] Season date labels: Heating season ends, month and day -> README#Setup
- [x] Season date labels: Cooling season starts, month and day -> README#Setup
- [x] Season date labels: Cooling season ends, month and day -> README#Setup
- [x] Dates recur yearly, both days belong to the season, a season may cross the new year -> README#Setup
- [x] Defaults from the latitude: northern 1 October to 30 April and 1 June to 30 September -> README#Setup
- [x] Defaults from the latitude: southern 1 April to 31 October and 1 December to 28 February -> README#Setup
- [x] An end on 28 February includes 29 February in a leap year -> README#Setup
- [x] Rejected dates: 29 February, a day that does not exist, equal start and end, empty fields -> README#Setup
- [x] Entries created before the season dates existed get the defaults once, mapping unchanged -> architecture
- [x] The defaults are stored; moving the home location does not move the seasons -> README#Setup
- [x] A second heat pump must use its own output statistics; the shared-output message -> README#Setup
- [x] Output shared between sections of one heat pump, and electrical or defrost statistics, do not count -> README#Setup
- [x] The shared-output check runs only when a heat pump is added, not in Configure -> README#Setup

### Choosing statistics

- [x] Choose statistics, not entities; the list includes external statistics -> README#Setup
- [x] A chosen statistic must exist in the recorder -> README#Setup
- [x] A chosen statistic must be an energy statistic (a power statistic in W is rejected) -> README#Setup
- [x] A chosen statistic must have a running sum (a mean-only statistic is rejected) -> README#Setup
- [x] The form shows an error per section, only the first problem, in a fixed order -> README#Setup
- [x] The error order: missing, not energy, no running sum, electricity missing, output missing, defrost twice, defrost corrects nothing -> README#Setup
- [x] The error order as a flowchart of the validation -> architecture
- [x] A defrost-only section gets neither the electricity nor the output error -> README#Setup
- [x] The message names the failing statistics grouped by section; fixing one may reveal the next -> README#Setup
- [x] An empty form asks for at least one service; a defrost statistic alone maps nothing -> README#Setup
- [x] Defrost error: may be mapped only once -> README#Setup
- [x] Defrost error: the defrost heat statistics of this section correct nothing -> README#Setup
- [x] A defrost statistic under an unconfigured service is fine when Overall is configured -> README#Setup
- [x] An external statistic has hourly values only, so its service is read hourly -> README#Setup; calculation
- [x] Example mapping with generic names for Heating -> README#Setup

### Example: Ecoforest ecoGEO with the author's ESPHome firmware

- [x] The ecoGEO mapping is one real example; the firmware exposes total energy sensors -> README#Setup
- [x] Entity IDs are written as sensor.<device>_ placeholders -> README#Setup
- [x] Table: Heating, Hot water, Cooling and Overall output and electrical statistics -> README#Setup
- [x] The firmware backfills counters; the measured-since date is the date the counters started -> README#Setup
- [x] The Total Defrost Energy counter is the defrost statistic, mapped under Heating, counting since 18 November 2026 -> README#Setup
- [x] Periods that start earlier than the defrost counter are partly corrected and flagged -> README#Setup

### Changing the cooling unit

- [x] A confirmation step appears when Cooling sensors already have long-term statistics -> README#Setup
- [x] Home Assistant cannot convert the statistics; it reports a repair and offers a fix in the statistics tools -> README#Setup
- [x] Until fixed or reverted, Home Assistant stops compiling new statistics for the Cooling sensors -> README#Setup
- [x] The integration never changes statistics; its own Cooling figures follow the new unit at once -> README#Setup
- [x] Submit saves the new unit; closing the dialog keeps the old one; no step without Cooling statistics -> README#Setup

### Changing the mapping later

- [x] Configure changes statistics, defrost, measured-since, season dates and unit with the same form -> README#Setup
- [x] The entry reloads on save; an emptied service loses its sensors -> README#Setup
- [x] Entity IDs belong to the service, so replacing a meter keeps them -> README#Setup
- [x] After mapping a new meter, periods start at its first day (the effective start rule) -> README#Setup
- [x] Mapping the old and the new meter together makes every period unknown once the old one stops -> README#Setup

## Sensors

- [x] Four period sensors per service and Overall under one device; Heating, Cooling and Overall also have a season sensor -> README#Sensors
- [x] State: a ratio with 2 decimals, no unit except Cooling in BTU/Wh, state class measurement -> README#Sensors
- [x] Unknown when the period is unknown; unavailable while a needed read has failed -> README#Sensors
- [x] Cooling shows BTU/Wh when selected; other sensors have no unit and no device class -> README#Sensors
- [x] Icons per service: radiator, water-boiler, snowflake, heat-pump; changeable per entity -> README#Sensors
- [x] Default entity ID follows the device and sensor name, with an example -> README#Sensors
- [x] Unique ID format with service and period parts, and the season parts -> README#Sensors
- [x] Entity IDs and history survive mapping changes; removed services lose their sensors at the next load -> README#Sensors
- [x] Attributes: output_energy and electrical_energy in kWh with 3 decimals, also when unknown by the 0.1 kWh rule -> README#Sensors
- [x] Attribute output_energy is always the measured output -> README#Sensors
- [x] Attribute period_start: after the start limit, in the Home Assistant time zone -> README#Sensors
- [x] Attribute includes_estimated -> README#Sensors
- [x] Defrost attributes appear on Heating, Hot water and Overall (seasons too) when a defrost statistic is mapped -> README#Sensors
- [x] Attribute defrost_energy -> README#Sensors
- [x] Attribute efficiency_uncorrected -> README#Sensors
- [x] Attribute defrost_since, present only when the period starts before it -> README#Sensors
- [x] The state equals (output - defrost) / electricity; all three are recorded like output_energy -> README#Sensors
- [x] The today sensor has daily and the month to date sensor has monthly lists of points (31 days, 24 months) -> README#Sensors
- [x] Defrost adds defrost_partial to each point -> README#Sensors
- [x] daily and monthly are excluded from the recorder -> README#Sensors

### Season sensors

- [x] A season sensor shows a whole season: heating for Heating and Overall, cooling for Cooling -> README#Sensors
- [x] State: season so far while running, last finished season between seasons -> README#Sensors
- [x] Unknown before the first season began, when its efficiency is unknown, or without valid season dates -> calculation
- [x] Unavailable while a read that the shown season needs has failed -> calculation
- [x] No attributes when no season began, without valid dates, or while unavailable -> calculation
- [x] With a dead mapped statistic the sensor keeps its attributes; unread seasons show null, finished ones keep their figures -> calculation
- [x] A season that began with unknown efficiency keeps its attributes with null efficiency -> calculation
- [x] The state has 2 decimals, state class measurement and the BTU/Wh unit for Cooling -> README#Sensors
- [x] Season attribute season_end -> README#Sensors
- [x] Season attribute complete -> README#Sensors
- [x] Season attribute ended -> README#Sensors
- [x] Season attribute seasons: the point fields and defrost fields, excluded from the recorder -> README#Sensors
- [x] Measured versus rated SCOP and SEER -> README#Sensors

### Update timing and caching

- [x] Updates every 5 minutes at second 30, once at load or reload; a value is at most about one period old -> README#Sensors
- [x] The update runs 20 seconds after Home Assistant compiles the 5-minute statistics -> architecture
- [x] Each update reads today's 5-minute statistics -> architecture
- [x] Periods end at the last common statistics; external statistics are read hourly -> dropped: duplicate of the Definitions lines (calculation)
- [x] Completed history is cached: months at load and once per month -> architecture
- [x] Completed days and first statistics hours (with the defrost baseline) are read once per day -> architecture
- [x] The statistics metadata is read at every update -> architecture
- [x] A read is repeated earlier when the window is outside the cached one, the last read failed, or a statistic lagged -> architecture
- [x] A failed read never breaks the integration; the sensors that need it are unavailable; logged once at info level -> README#Sensors
- [x] Finished seasons are computed from the running counters at the two boundaries, not summed from days -> architecture
- [x] A boundary is read at load, when its season has just ended, once more the next day, and when a first hour moves -> architecture
- [x] A failed boundary read is tried again at the next update; a read before the statistic caught up is repeated -> architecture
- [x] A boundary whose statistic had no hourly statistics in the 31 days before it is not read again -> architecture
- [x] A missing boundary reading makes only the seasons that need it unknown -> architecture
- [x] A failed boundary read makes the sensor unavailable unless an earlier read is kept; a failed next-day read keeps the figure -> architecture
- [x] While the recent-statistics read fails, a boundary that needs its last time counts as failed -> architecture
- [x] Ten updates in a day read no finished season more than once -> architecture
- [x] The running season is summed from the same cached months, days and today as year to date -> architecture

### After a statistics backfill

- [x] A backfill moves a first statistics hour; the daily refresh notices it by itself -> architecture
- [x] To see the change at once, reload the entry (path in the UI); reloading clears the cache -> README#Sensors
- [x] A backfill that does not move the first hour is not noticed by cached finished seasons; reload -> architecture
- [x] A changed first sum of a defrost statistic: the baseline is re-read daily, seasons keep cached readings until reload -> architecture

### Example dashboard cards

- [x] Entity IDs in examples are placeholders; none of the examples use the mean statistic -> README#Example dashboard cards
- [x] Entities card YAML, one row per period -> README#Example dashboard cards
- [x] Per-day apexcharts-card chart YAML and its data_generator -> README#Example dashboard cards
- [x] Per-month apexcharts-card chart YAML -> README#Example dashboard cards
- [x] Per-season markdown card: description and YAML -> README#Example dashboard cards
- [x] The defrost_partial mark appears only with a defrost statistic; the card uses default(false) for strict mode -> README#Example dashboard cards

### Example automation

- [x] Automation YAML: a persistent notification when month to date Heating falls below 3; the real entity ID is found under Settings, Devices & services, in the entry's device -> README#Example automation
- [x] The numeric_state trigger does not fire for unknown or unavailable -> README#Example automation

## Removing the integration

- [x] Step 1: delete the entries in Settings; the last deletion offers an uninstall from the Marketplace -> README#Removing the integration
- [x] Step 2: remove the files, depending on how you installed it -> README#Removing the integration
- [x] Marketplace: uninstall in the repository menu; with an entry still set up it offers Delete and uninstall -> README#Removing the integration
- [x] Manual copy: delete the integration folder -> README#Removing the integration
- [x] Step 3: restart, also after a Marketplace uninstall -> README#Removing the integration
- [x] Long-term statistics of the removed sensors stay; how to delete them in the statistics tools -> README#Removing the integration
- [x] The statistics you mapped are not touched -> README#Removing the integration

## Known limitations

- [x] Delay of about 5 minutes -> README#Known limitations
- [x] External statistics are read hourly, at most 2 hours behind -> README#Known limitations
- [x] No cost figures -> README#Known limitations
- [x] Only as good as the mapped counters -> README#Known limitations
- [x] Short periods: the defrost correction is meant for a day or longer -> README#Known limitations
- [x] Measured, not rated -> README#Known limitations
- [x] Cooling unit change effect on Home Assistant statistics -> README#Known limitations

## Troubleshooting

### Repair issues

- [x] One repair issue per heat pump and statistic, checked every update, found under Repairs, cleared by itself -> README#Troubleshooting
- [x] Issues cannot be fixed from Repairs; every mapped statistic of a configured service is checked; a defrost statistic that corrects nothing is not -> README#Troubleshooting
- [x] Issue: Statistic missing, and the sensors are unknown, not unavailable -> README#Troubleshooting
- [x] Issue: Statistic is not an energy statistic, with the Home Assistant unit-change behaviour -> README#Troubleshooting
- [x] Issue: Statistic has no running sum -> README#Troubleshooting
- [x] Issue: Statistic stopped updating, after 2 hours, with the effect on periods -> README#Troubleshooting
- [x] Issue: Statistic has no recent statistics -> README#Troubleshooting
- [x] The order of the checks: missing, not energy, no running sum, stopped -> README#Troubleshooting
- [x] The metadata is read every update; no issue before the first metadata read; a failed read is not reported as stopped -> README#Troubleshooting

### External statistics must be at most 2 hours behind

- [x] An external statistic must be at most 2 hours behind or it raises Statistic stopped updating, with the effect on periods and points -> README#Troubleshooting

### A statistic restarts at 0

- [x] After a reset to 0 and a gap, the first change equals the whole running sum; repair with the statistics tools -> README#Troubleshooting

### Sensors are unavailable

- [x] A sensor is unavailable while a needed read has failed; others stay available -> README#Troubleshooting
- [x] Each failure is logged once at info level, and once when it works again, with example lines -> README#Troubleshooting
- [x] The read names: month, day, hour, 5minute, metadata, first_hours, boundaries -> README#Troubleshooting
- [x] Logger configuration YAML to see the info lines -> README#Troubleshooting
- [x] Sensors return at the first update where the read succeeds; the diagnostics show the last error -> README#Troubleshooting

### Diagnostics

- [x] How to download diagnostics and what they hold; nothing is redacted; attach when reporting -> README#Troubleshooting

## Definitions

- [x] Efficiency is a ratio of energy changes; the worked example 180.0 kWh over 50.0 kWh is 3.60; several outputs are summed -> calculation
- [x] Not a time average; the example of 8.91 kWh over 2.86 kWh is 3.12 against a COP average of 4.0 -> calculation
- [x] The 0.1 kWh rule -> calculation
- [x] Periods in the Home Assistant time zone: starts, the rolling 12 months rule, the 29 February 2028 example, daylight saving -> calculation
- [x] When a day starts: the first whole UTC hour at or after local midnight, the Asia/Kolkata example, the missing midnight -> calculation
- [x] Period start limited to the mapped history, with the 13 November 14:00 example -> calculation
- [x] The sensor reports the effective start; a defrost statistic never limits it -> calculation
- [x] A limited period that has not begun is unknown until tomorrow; a new statistic with only 5-minute statistics is unknown until the next day -> calculation
- [x] The daily and monthly series are limited the same way; a defrost statistic with only 5-minute statistics does not make a service unknown -> calculation
- [x] After a backfill extends the history, periods are unknown until the older statistics are read -> calculation
- [x] Periods end at the last common statistics, with the 08:20 and 10:20 example -> calculation
- [x] No 5-minute statistics in the last 3 hours and none today, or ending before today: unknown -> calculation
- [x] Never a partial figure: unknown rather than 0 when a read did not cover the period or lagged -> calculation
- [x] A legitimate 0.00 is shown as 0.00 -> calculation
- [x] Every sensor is unavailable until the metadata has been read once; a later failed read keeps the metadata -> calculation
- [x] Unknown versus unavailable: when each applies -> calculation
- [x] Overall with hourly plus a 5-minute statistic is unavailable for periods using completed days or months while the 5-minute read fails -> calculation
- [x] Which reads a period sensor needs, and the effect of failed month, day or 5-minute reads -> calculation
- [x] Season sensor read needs; the boundary reads and kept earlier reads -> calculation
- [x] Every sensor of a service is unavailable until the metadata and the first hours were read once; later failures keep the last good values -> calculation
- [x] An unavailable sensor has no attributes; series attributes can miss points -> calculation
- [x] Automations must test for unavailable as well as unknown -> README#Example automation
- [x] External statistics read hourly, with the 14:20 and 14:00 example -> calculation
- [x] The defrost correction: the formula, the 36.8 kWh example and the Overall example -> calculation
- [x] Cooling is never corrected; an unconfigured service's defrost statistic corrects only Overall; the same correction in series and seasons -> calculation
- [x] Defrost history never limits a period; the year to date example on 22 November 2026 -> calculation
- [x] The defrost baseline: counts from the end of the first hour, first sum as baseline, the 500.0 kWh example -> calculation
- [x] defrost_since and defrost_partial flags, with the 18 and 19 November example -> calculation
- [x] A finished season before the defrost statistic, and one that spans its start (the 520.0 kWh example) -> calculation
- [x] A defrost statistic with only 5-minute statistics counts as starting now; the day's figure can drop slightly -> calculation
- [x] A service read hourly has no defrost hourly statistics until compiled: unknown for at most about an hour -> calculation
- [x] Unknown, never a fallback: the corrected figure is unknown when the defrost energy is unknown -> calculation
- [x] The uncorrected efficiency stays available as an attribute where output and electricity are known -> calculation
- [x] Defrost statistics count as mapped statistics for the rules above; a corrected output of 0 or less is unknown -> calculation
- [x] The 0.1 kWh rule stays on electricity, with the 0.40 example -> calculation
- [x] Valid per day or longer; no hourly figure -> calculation
- [x] Seasons: from the start of the start day to the end of the end day, the default examples, crossing the new year, 28 February -> calculation
- [x] A season is a period: the 9000.0 over 2500.0 example, the history limit, the 14 November example, never partial -> calculation
- [x] A season with unknown efficiency keeps its place with a null efficiency -> calculation
- [x] The state between seasons, with the 15 January 2027 and 15 July 2027 examples -> calculation
- [x] Unknown before the first season began in the mapped history (the Cooling example) -> calculation
- [x] The history lists every season from the one containing the history start (the 2023 example) -> calculation
- [x] Season flags: complete, ended, estimated -> calculation
- [x] Finished seasons are read once from the counters, equal to the sum of its days -> calculation
- [x] The first update after a season ends reports it as ended with the whole season -> calculation
- [x] Daily and monthly series: the last 31 days and 24 months, no point for an unknown efficiency -> calculation
- [x] Estimated marks: measured-since, covered start, the November 2026 example -> calculation

## Development

- [x] There are two sets of tests -> development
- [x] tests/ checks the pure modules and runs anywhere; the lint entry point runs ruff, the format check, these tests and a compile check -> development
- [x] The lint entry point needs uv, runs every tool at an exact version -> development
- [x] The command python scripts/lint.py -> development
- [x] The lint script prints the versions, runs every step, exits 0, 1 or 2 -> development
- [x] The --fix flag, and the ruff settings from Home Assistant core at tag 2026.11.2 -> development
- [x] tests_ha/ runs in Home Assistant's test harness; CI or Linux or macOS only -> development
- [x] CI measures line and branch coverage over both folders; the five commands in order -> development
- [x] The coverage command block (five commands, byte for byte) -> development
- [x] The run of tests/ uses the lint pins and no Home Assistant -> development
- [x] The job fails below 100 % for config_flow.py, or below 95 % in total or per module -> development
- [x] The coverage gate prints modules below the threshold and exits 0, 1 or 2 -> development
- [x] CI runs four jobs: hassfest, the HACS action, lint, Home Assistant tests -> development
- [x] The brand images are generated by scripts/brand.py; the geometry is the source -> development
- [x] The command python scripts/brand.py, the optional output folder, the icon test -> development

## License

- [x] MIT, see LICENSE -> README#License
