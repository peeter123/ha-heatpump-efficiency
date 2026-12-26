# Heat Pump Efficiency

A Home Assistant custom integration that shows a heat pump's real efficiency over any period: today, month to date, year
to date, rolling 12 months, and per day and per month. The efficiency is a ratio of energy changes taken from Home
Assistant's long-term statistics. It never averages live COP readings over time.

It is universal: you map your own energy statistics in the setup UI (heat output and electricity, per service and for
Overall). It only reads statistics. It never imports, adjusts or clears statistics, never calls services of other
integrations and never controls a heat pump. Cost is not part of the integration: it creates no cost entities.

![The efficiency sensors per service (Cooling, Heating, Hot water and Overall) with their icons,
on the integration's device page](docs/sensors.png)

*The author's own installation (an Ecoforest ecoGEO heat pump), shown as an example. On another installation the
device and sensor names follow the name you give the integration entry.*

## Status

Version 0.4.0. The integration is installable through the Home Assistant Marketplace from its GitHub link (see
Installation). It declares the Gold tier of Home Assistant's Integration Quality Scale. The record of every rule, with
the reason for each exemption and open item, is in
[quality_scale.yaml](custom_components/heatpump_efficiency/quality_scale.yaml).

## Use cases

- See what your heat pump really delivered per kWh of electricity today, this month, this year and over the last
  12 months, the way your meters count it.
- Follow each service (Heating, Hot water, Cooling) and the whole unit (Overall) separately. A cooling figure,
  especially in BTU/Wh, is not comparable with a heating figure.
- Follow the efficiency per day and per month in a chart, and per season in a table (see "Example dashboard cards"),
  for example to see the effect of a changed setting or a service visit.
- Measure a seasonal performance factor of your own installation, as it really ran, next to the rated SCOP or SEER
  of the data sheet (see "Measured versus rated SCOP and SEER").
- Correct the efficiency for the heat a defrost takes from the circuit, when you have a statistic for it (see [The
  defrost correction](docs/calculation.md#the-defrost-correction-and-its-baseline)).

## How it calculates

- **A ratio of energy changes.** The change of the mapped output energy divided by the change of the mapped electrical
  energy, never a time average of live COP readings.
- **The 0.1 kWh rule.** Below 0.1 kWh of electricity in a period, the efficiency is unknown.
- **Never a partial figure.** A period that a read did not cover is unknown, not 0.
- **Unknown versus unavailable.** Unknown: every read worked and there is still no figure. Unavailable: there is no
  result yet after a load, or a read that the value needs has failed.

The full rules, the worked examples and diagrams are in [docs/calculation.md](docs/calculation.md).

## Supported heat pumps

Any installation for which Home Assistant has energy statistics of both the heat delivered and the electricity used, for
example from the heat pump's own counters or from a heat meter and an electricity meter. You map them yourself in the
setup UI. The integration is not tied to a make or model, talks to no device and needs no cloud account. The statistics
must be energy statistics with a running sum (see "Choosing statistics"). Without such counters a heat pump cannot be
used. With only power sensors (W), Home Assistant's Integral helper (a Riemann sum integral) can create an energy
sensor. One example mapping is under "Example: Ecoforest ecoGEO with the author's ESPHome firmware".

## Installation

Requires Home Assistant 2026.11.0 or newer and the recorder (on by default).

- **Home Assistant Marketplace:** open Settings, Marketplace, choose Add from link, enter this repository's GitHub link
  (`https://github.com/peeter123/ha-heatpump-efficiency`) and choose Add. If GitHub is not connected yet, you are asked
  to connect it first, and if it asks for the Type, choose Integration. Then open the repository, choose Install and
  restart Home Assistant. HACS is built into Home Assistant as the Marketplace, and existing HACS installs move over by
  themselves.
- **Manual copy:** copy the folder `custom_components/heatpump_efficiency` into the `custom_components` folder of your
  Home Assistant configuration, next to `configuration.yaml`, and restart Home Assistant.

After the restart go to Settings, Devices & services, Add integration, and search for "Heat Pump Efficiency".

## Setup

Add the integration once per heat pump (a second heat pump is a second entry with its own mapping). The form has a name
and five sections. Heating and Overall are expanded, the others collapsed. Home Assistant needs no YAML.

- **Name:** the name of this heat pump. It becomes the name of the entry and of its device.
- **Heating**, **Hot water**, **Cooling** and **Overall:** one section each. A service you leave empty is not configured
  and gets no sensors, and at least one section must be filled. Overall can use a whole-unit meter that includes
  standby. Each section has these fields:
  - **Output energy statistics:** one or more statistics of the heat delivered (for Cooling, the heat removed), added
    together.
  - **Electrical energy statistics:** one or more statistics of the electricity used for that service, added together.
    Required as soon as an output statistic is chosen, and the reverse.
  - **Measured since:** optional. The first day for which the history is measured rather than estimated. It only marks
    points and periods as including estimated history (see [Estimated marks](docs/calculation.md#estimated-marks)).
    Leave it empty when all history is measured. A date on a service without statistics is not kept.
  - **Cooling efficiency unit:** only in Cooling. **W/W** (the default) or **BTU/Wh**, where BTU/Wh = W/W x 3.412142
    (1 W = 3.412142 BTU/h). It applies to every Cooling figure. Overall always stays in W/W. W/W is not stored, so a
    unit alone does not configure Cooling, and BTU/Wh is dropped when Cooling is left empty (see "Changing the cooling
    unit").
  - **Defrost heat statistics:** only in Heating and Hot water, optional. One or more statistics of the heat a defrost
    takes from that circuit (energy with a running sum), added together. With one mapped, the efficiency of that service
    and of Overall is corrected (see [The defrost
    correction](docs/calculation.md#the-defrost-correction-and-its-baseline) and "Sensors" for the attributes it adds).
    The field alone does not configure the service: a Heating section with only a defrost statistic gets no Heating
    sensors, and its measured-since date is not kept. It still corrects Overall when Overall is configured. A statistic
    may be mapped only once (see "Choosing statistics"). Where to map it:
    - A unit that always takes its defrost heat from one circuit by a setting: under that service.
    - A reverse-cycle unit takes the heat from whichever circuit is active, so split counters are mapped one per
      service. A single counter maps under the dominant service: Overall, which subtracts the sum of both sections,
      stays exact, and the Heating and Hot water split is approximate.
    - A water-side heat meter that counts the heat flowing back in both directions already subtracts the defrost heat:
      leave the field empty, or the same heat is corrected twice and the integration cannot tell.
    - **Entries from earlier versions:** an entry created while a separate slot held a defrost heat statistic gets that
      statistic moved once into this field of the Heating section, and the Heating figures are corrected from the
      first update after it loads. Check that it belongs under Heating, and move it to Hot water in Configure if not. Every
      case is in [Entries from earlier versions](docs/architecture.md#config-entry-versions-and-migrations).
- **Season dates:** a collapsed section (it expands only on an error) with the first and the last day of the heating
  season and of the cooling season. Each date is a month (a dropdown) and a day (1 to 31):
  **Heating season starts: month**, **Heating season starts: day**, **Heating season ends: month**,
  **Heating season ends: day**, **Cooling season starts: month**, **Cooling season starts: day**,
  **Cooling season ends: month** and **Cooling season ends: day**.

The dates recur every year and both days belong to the season. A season whose start is later in the year than its end
crosses the new year (the default heating season in the north). The form is filled in from Home Assistant's latitude:
- northern hemisphere (a latitude of 0 or more, also when none is set): heating season 1 October to 30 April, cooling
  season 1 June to 30 September;
- southern hemisphere: heating season 1 April to 31 October, cooling season 1 December to 28 February.

An end on 28 February includes 29 February in a leap year. The form rejects 29 February itself, a day that does not
exist in its month (such as 31 April), a season whose start equals its end, and an empty month or day, with an error on
the section and nothing stored. The defaults are stored, so moving the home location later does not move the seasons. An
entry created before the season dates existed gets the defaults once (see
[Entries from earlier versions](docs/architecture.md#config-entry-versions-and-migrations)).

A second heat pump must use its own output statistics. When an output statistic you choose, in any section including
Overall, is already an output statistic of another entry, the setup ends with the message "This heat pump is already
configured: another entry of this integration already uses these output statistics:" followed by the shared statistics,
and no entry is created. Output statistics shared between the sections of the same heat pump (for example Overall
reusing the Heating output), and electrical or defrost statistics, do not count. The check runs only when a heat pump is
added, not in Configure.

### Choosing statistics

Choose statistics, not entities: the list shows every statistic the recorder knows, including external statistics
imported by another integration (for example a utility meter import). A chosen statistic must exist in the recorder, be
an energy statistic (kWh, Wh, MWh and so on; a power statistic in W is rejected) and have a running sum (a statistic
with only a mean is rejected).

The form is shown again with an error on each section that has a problem. A section shows only its first problem, in
this order: a statistic that does not exist, a statistic that is not an energy statistic, a statistic without a running
sum, electricity missing, output missing, a defrost statistic mapped twice, a defrost statistic that corrects nothing
(see the [flowchart](docs/architecture.md#setup-validation-order)). A defrost-only section gets neither the electricity
nor the output error. The message names the failing statistics, grouped by section (for example
`heating: sensor.a; cooling: sensor.b`), and fixing one problem may reveal the next. A form with nothing mapped asks for
at least one service, and a defrost statistic alone maps nothing. The two defrost errors are shown on the section of the
defrost field: **a defrost heat statistic may be mapped only once** (the same statistic in both sections, or also an
output or electrical statistic; the message names it) and
**the defrost heat statistics of this section correct nothing** (the service and Overall are not configured). A defrost
statistic under an unconfigured service is fine when Overall is configured, because Overall subtracts it.

An external statistic has only hourly values, so its service is read hourly (see [External statistics read
hourly](docs/calculation.md#external-statistics-read-hourly)). An example mapping for Heating uses
`sensor.heat_pump_heat_energy` (output) and `sensor.heat_pump_electric_energy` (electricity).

### Example: Ecoforest ecoGEO with the author's ESPHome firmware

This is one real mapping, shown as an example only. The author's own ESPHome firmware for the ecoGEO, which is not
public, exposes total energy sensors (kWh, total increasing). The entity IDs depend on the device name you chose, so
they are written as `sensor.<device>_...`, followed by the firmware's entity names as slugs.

| Service | Output energy | Electrical energy |
|---|---|---|
| Heating | `sensor.<device>_total_heating_energy_dg1` | `sensor.<device>_total_electrical_energy_dg1` |
| Hot water | `sensor.<device>_total_heating_energy_dhw` | `sensor.<device>_total_electrical_energy_dhw` |
| Cooling | `sensor.<device>_total_cooling_energy` | `sensor.<device>_total_electrical_energy_cooling` |
| Overall | `sensor.<device>_total_daily_heating_energy` and `sensor.<device>_total_daily_cooling_energy` | `sensor.<device>_total_metered_energy` |

The firmware can backfill earlier hours into these counters. The measured-since date of a service is the date the
firmware's own counters started, and earlier hours are copied or estimated, so set it per service. The firmware's
`Total Defrost Energy` counter (`sensor.<device>_total_defrost_energy`) is the defrost heat statistic of this example,
mapped under Heating. It counts since 18 November 2026 and is not backfilled, so periods and points that start earlier
are only partly corrected and are flagged (see [The defrost
correction](docs/calculation.md#the-defrost-correction-and-its-baseline)).

### Changing the cooling unit

When you change the Cooling efficiency unit in Configure and any Cooling sensor already has long-term statistics, a
confirmation step is shown before anything is saved. Home Assistant cannot convert those statistics to the new unit.
After you save, it reports the unit change as a repair and offers its fix in the statistics tools (Settings, Tools,
Statistics). Until you fix the statistics there, or change the unit back, it stops compiling new long-term statistics
for the Cooling sensors. This integration never changes statistics, and its own Cooling figures follow the new unit at
once. Choose Submit to save the new unit, or close the dialog to keep the current one and store nothing. With no Cooling
statistics yet, there is no step.

### Changing the mapping later

Open the integration, choose Configure on the heat pump, and change the statistics, the defrost heat statistics, the
measured-since dates, the season dates and the Cooling efficiency unit with the same form (without the name). The
current values are filled in. The entry reloads when you save, and a service you empty loses its sensors. Sensor entity
IDs belong to the service, so replacing a meter keeps them. The figures do change: after you map a new meter's output or
electrical statistic, the periods start at that statistic's first day. The effective start is the latest first hour of
the mapped output and electrical statistics, and a defrost statistic never limits it. If you map the old and the new
meter together, every period of that service becomes unknown once the old meter has stopped, because it then has no
recent statistics (see [The end at the last common
statistics](docs/calculation.md#the-end-at-the-last-common-statistics)).

## Sensors

Each configured service (Heating, Hot water, Cooling) and Overall gets four period sensors under one device named after
the heat pump: **today**, **month to date**, **year to date** and **rolling 12 months**. Heating, Cooling and Overall
also get a **season** sensor (see "Season sensors"). Hot water has none. A service that is not configured gets no
sensors.

- The state is the efficiency, a ratio such as 3.60, with 2 decimals and state class measurement, so Home Assistant
  writes no logbook entries. It is unknown when the period is unknown, and unavailable until the first update after a
  load has finished and while a statistics read that its value needs has failed (see [Unknown or
  unavailable](docs/calculation.md#unknown-or-unavailable)).
- The Cooling sensors show the unit `BTU/Wh` when the Cooling efficiency unit is BTU/Wh (the W/W ratio times 3.412142)
  and no unit when it is W/W, so W/W entities are the same as before. The other sensors, Overall included, have no unit.
  No sensor has a device class.
- Icons per service, also on the season sensor: `mdi:radiator` for Heating, `mdi:water-boiler` for Hot water,
  `mdi:snowflake` for Cooling and `mdi:heat-pump` for Overall. You can choose another icon in the entity's settings.
- The default entity ID follows the device and sensor names when the entity is first created, for example
  `sensor.heat_pump_hot_water_month_to_date` for a heat pump named "Heat Pump" (these names are examples).
- The unique ID is `<config entry id>_<service>_<period>`, with the service `heating`, `hot_water`, `cooling` or
  `overall` and the period `today`, `month_to_date`, `year_to_date` or `rolling_12_months`. A season sensor ends in
  `heating_season` (Heating and Overall) or `cooling_season` (Cooling), for example
  `<config entry id>_overall_heating_season`.
- Entity IDs and history survive changes to the mapping. A removed service's sensors leave the entity registry at the
  next load.

Attributes of every sensor:

- `output_energy` and `electrical_energy`: the summed energies of the period in kWh with 3 decimals, also when the
  efficiency is unknown because of the 0.1 kWh rule. `output_energy` is always the measured output, also when a defrost
  correction applies.
- `period_start`: the start of the period as an ISO timestamp in the Home Assistant time zone, after the period start
  limit (the effective start).
- `includes_estimated`: true when the period starts before the measured-since date of its service.

When a defrost heat statistic is mapped for a service (see [The defrost
correction](docs/calculation.md#the-defrost-correction-and-its-baseline)), its Heating, Hot water and Overall sensors,
season sensors included, have three more attributes. Cooling and services without one never do:

- `defrost_energy`: the summed defrost heat of the period in kWh with 3 decimals, null when it is unknown.
- `efficiency_uncorrected`: output over electricity without the correction, by the same rules as the efficiency (null
  when an energy is unknown or the electricity is below 0.1 kWh).
- `defrost_since`: the point from which its defrost statistics are counted. It is the end of the latest first statistics
  hour of its defrost statistics, as an ISO timestamp in the Home Assistant time zone. It is present only when the
  period starts before that point, so the period is partly uncorrected.

The state equals (`output_energy` - `defrost_energy`) / `electrical_energy` up to rounding. All three are recorded like
`output_energy`.

The **today** sensor also has `daily` and the **month to date** sensor `monthly`: lists of points
`{"start": ISO timestamp, "efficiency": number, "estimated": true or false}` for the last 31 days and the last
24 months. With a defrost statistic mapped, each point also has `"defrost_partial": true or false`, true when the point
starts before its `defrost_since` point (the end of the latest first statistics hour of its defrost statistics), so its
correction is partial. These two attributes are excluded from the recorder (they are large), so only the current state
carries them.

### Season sensors

The Heating, Overall and Cooling season sensors show the efficiency of a whole season (see
[Seasons](docs/calculation.md#seasons)): the heating season for Heating and Overall, the cooling season for Cooling.
While a season runs the sensor is that season so far, and between seasons the last finished season. When it is unknown
or unavailable, and what its attributes are then, see [Season sensor states](docs/calculation.md#season-sensor-states).
The state has 2 decimals, state class measurement and, for Cooling in BTU/Wh, the unit `BTU/Wh`.

Attributes of a season sensor, besides the `output_energy`, `electrical_energy`, `period_start` (here the covered start
of the season) and `includes_estimated` of the other sensors:

- `season_end`: the natural end of the season, as an ISO timestamp in the Home Assistant time zone.
- `complete`: true when the start of the season is not cut by the start of the mapped history.
- `ended`: true when the season is finished.
- `seasons`: every season from the first one in the mapped history, oldest first, as points
  `{"start", "end", "efficiency", "output_energy", "electrical_energy", "estimated", "complete", "ended"}` (`efficiency`
  is null when unknown). With a defrost statistic mapped, each point also has `defrost_energy` (kWh, 3 decimals, null
  when unknown) and `defrost_partial` (true when the season starts before its `defrost_since` point, the end of the
  latest first statistics hour of its defrost statistics). The attribute is excluded from the recorder, so only the
  current state carries it.

**Measured versus rated SCOP and SEER.** A season sensor is the measured seasonal figure, a seasonal performance
factor. It is the heat or cooling energy over the electrical energy of the season, as the installation really ran. It
includes defrosting, pumps and standby as far as the mapped meters count them. It is not the rated SCOP (heating) or
SEER (cooling) of a data sheet. The rating is calculated for standard climates, load profiles and temperatures. The
measured value is the one that matches your bill. The Cooling season figure is in the Cooling unit of the setup.

### Update timing and caching

The sensors update every 5 minutes at second 30, for example at 12:05:30, and once right after the integration loads or
reloads. That first update runs in the background: Home Assistant does not wait for it, and every sensor of the entry is
unavailable until it has finished. Each update reads today's 5-minute statistics, so a value is at most about one
5-minute period old, and completed history is cached. A failed read never breaks the integration: the sensors that need
it are unavailable until it succeeds, the others keep their figure, and the failure is logged once at info level (see
"Sensors are unavailable"). The schedule and the cache are in [The read
schedule](docs/architecture.md#the-read-schedule).

**Automations that run at start-up:** Home Assistant can report that it has started while the sensors are still
unavailable. An automation that reads them at that moment has to allow for it, for example by waiting until the sensor
is no longer unavailable.

### After a statistics backfill

When you import or repair older statistics, the daily refresh at the first update after midnight notices a moved first
statistics hour by itself. To see the change at once, reload the entry: Settings, Devices & services, the heat pump
entry, the menu, Reload. Reloading keeps nothing cached. Also reload after a backfill that rewrites the counters without
moving a first statistics hour. Reload as well after one that changes the first sum of a defrost statistic without
moving its first hour. Cached finished seasons notice neither (see [After a statistics
backfill](docs/architecture.md#after-a-statistics-backfill)).

### Example dashboard cards

The entity IDs below are examples: replace them with those of your sensors. None of the examples use the statistics
`mean`, because an average of efficiencies is not the efficiency of a period. The charts read the points the integration
already computed.

Entity cards, one per period:

```yaml
type: entities
title: Hot water efficiency
entities:
  - entity: sensor.heat_pump_hot_water_today
    name: Today
  - entity: sensor.heat_pump_hot_water_month_to_date
    name: Month to date
  - entity: sensor.heat_pump_hot_water_year_to_date
    name: Year to date
  - entity: sensor.heat_pump_hot_water_rolling_12_months
    name: Rolling 12 months
```

Per-day chart with the custom [apexcharts-card](https://github.com/RomRider/apexcharts-card) (install it from the
Marketplace first). Its `data_generator` builds the points from the `daily` attribute: a JavaScript function body that
returns `[timestamp in ms, value]` pairs.

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Hot water efficiency per day
graph_span: 31d
span:
  end: day
series:
  - entity: sensor.heat_pump_hot_water_today
    type: column
    data_generator: |
      return (entity.attributes.daily || []).map((p) => {
        return [new Date(p.start).getTime(), p.efficiency];
      });
```

Per-month chart from the `monthly` attribute:

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Hot water efficiency per month
graph_span: 2y
span:
  end: month
series:
  - entity: sensor.heat_pump_hot_water_month_to_date
    type: column
    data_generator: |
      return (entity.attributes.monthly || []).map((p) => {
        return [new Date(p.start).getTime(), p.efficiency];
      });
```

Per-season table with a markdown card: one row per season and service, from the `seasons` attribute of the season
sensors. The label comes from the season's natural dates: its year, or the years it spans for a season that crosses the
new year. The card assumes the heating season does and the cooling season does not. A season cut by the history start is
flagged with its covered start, and a running one as running. Remove the rows of services that are not configured, and
the "Defrost partial" legend line when no defrost statistic is mapped.

```yaml
type: markdown
title: Efficiency per season
content: |
  {%- set src = [('Heating', 'sensor.heat_pump_heating_heating_season'), ('Overall', 'sensor.heat_pump_overall_heating_season'), ('Cooling', 'sensor.heat_pump_cooling_cooling_season')] -%}
  {%- set ns = namespace(rows=[]) -%}
  {%- for name, eid in src -%}
  {%- set i = loop.index -%}
  {%- for p in state_attr(eid, 'seasons') or [] -%}
  {%- set y = (p.end[:4] | int) if name == 'Cooling' else (p.end[:4] | int) - 1 -%}
  {%- set label = y ~ '' if name == 'Cooling' else y ~ '/' ~ ((y + 1) ~ '')[2:] -%}
  {%- set notes = ([] if p.complete else ['from ' ~ as_datetime(p.start).strftime('%-d %b %Y')]) + ([] if p.ended else ['running']) + (['estimated'] if p.estimated else []) + (['defrost partial'] if p.defrost_partial | default(false) else []) -%}
  {%- set ns.rows = ns.rows + [{'key': y ~ ('0' if name == 'Cooling' else i), 'season': label, 'name': name, 'eff': '%.2f' | format(p.efficiency) if p.efficiency is not none else 'unknown', 'out': '%.1f' | format(p.output_energy) if p.output_energy is not none else 'unknown', 'el': '%.2f' | format(p.electrical_energy) if p.electrical_energy is not none else 'unknown', 'notes': notes | join(', ')}] -%}
  {%- endfor -%}
  {%- endfor %}
  | Season | Service | Efficiency | Output (kWh) | Electricity (kWh) | Notes |
  |:--|:--|--:|--:|--:|:--|
  {% for r in ns.rows | sort(attribute='key') -%}
  | {{ r.season }} | {{ r.name }} | {{ r.eff }} | {{ r.out }} | {{ r.el }} | {{ r.notes }} |
  {% endfor %}
  Estimated: includes history from before the measured-since date.
  Defrost partial: the season starts before its defrost statistics are counted (from the end of their first statistics hour), so it is only partly corrected.
```

The `defrost_partial` mark appears only on points of a service with a defrost statistic mapped. The other points have no
such key, which the card's `default(false)` handles: the markdown card renders templates in strict mode, where an
undefined key is an error.

### Example automation

This automation sends a persistent notification when the month-to-date Heating efficiency falls below 3. The entity ID
is an example: find yours under Settings, Devices & services, in the heat pump entry and its device. A `numeric_state`
trigger does not fire while the sensor is unknown or unavailable. An automation that must react to both has to test for
`unavailable` as well as `unknown`.

```yaml
alias: Heat pump efficiency is low
triggers:
  - trigger: numeric_state
    entity_id: sensor.heat_pump_heating_month_to_date
    below: 3
actions:
  - action: persistent_notification.create
    data:
      title: Heat pump efficiency
      message: >-
        The month-to-date Heating efficiency is {{ states('sensor.heat_pump_heating_month_to_date') | float | round(2) }}.
```

## Removing the integration

1. Go to Settings, Devices & services, open the heat pump entry, open its menu and choose Delete. This removes the
   entry, its device, its sensors and its repair issues. Do this for every heat pump entry. When you delete the last
   entry and the integration came from the Marketplace, Home Assistant asks "Also uninstall Heat Pump Efficiency?".
   Choose Uninstall to skip step 2.
2. Remove the files:
   - **Marketplace:** open Settings, Marketplace, open the repository, and choose Uninstall in its menu. If an entry is
     still set up, it offers "Delete and uninstall", which deletes the entries with their devices and entities and
     uninstalls the integration.
   - **Manual copy:** delete the folder `custom_components/heatpump_efficiency`.
3. Restart Home Assistant, also after uninstalling through the Marketplace.

The long-term statistics of the removed sensors stay in the recorder: Home Assistant never purges long-term statistics,
and the recorder's `purge_keep_days` option does not apply to them. The integration never changes them either. To remove
them, open Settings, Tools, Statistics, select the statistics of the removed sensors and choose Delete selected
statistics. The statistics you mapped, which belong to other integrations, are not touched.

## Known limitations

- **Delay of about 5 minutes.** A value is at most about one 5-minute period old (see "Update timing and caching").
- **External statistics are read hourly.** A service or Overall that uses one (imported by another integration) ends at
  its last hourly statistic. It must be at most 2 hours behind, or a repair issue is raised (see "External statistics
  must be at most 2 hours behind").
- **No cost figures.** The integration shows efficiency only. It has no price source and creates no cost entities.
- **Only as good as the mapped counters.** A meter that misses energy, includes or leaves out standby, restarts at 0 or
  has estimated history gives a figure that reflects that (see "A statistic restarts at 0" and [Estimated
  marks](docs/calculation.md#estimated-marks)).
- **Short periods.** The defrost correction is meant for a day or longer (see [Valid per day or
  longer](docs/calculation.md#valid-per-day-or-longer)).
- **Measured, not rated.** A season sensor is not the rated SCOP or SEER of a data sheet.
- **Cooling unit change.** When the Cooling sensors already have long-term statistics, a change of the Cooling
  efficiency unit makes Home Assistant stop compiling new long-term statistics for them. This lasts until you fix the
  statistics or change the unit back (see "Changing the cooling unit").

## Troubleshooting

### Repair issues

The integration checks every mapped statistic of every configured service after each update (every 5 minutes): the
output, the electrical and the defrost statistics, except a defrost statistic that corrects nothing. It raises one
repair issue per heat pump and statistic that has a problem, found under Settings, System, Repairs. Each issue names the
heat pump and the statistic. It disappears by itself at the next check once the problem is gone, when the statistic is
no longer mapped, or when the entry is removed. The issues cannot be fixed from the Repairs screen. They tell you what
to change.

- **Statistic missing for (heat pump):** the mapped statistic no longer exists, for example because the entity was
  renamed or removed. Choose Configure on the heat pump and map a statistic that exists. The sensors that use it are
  unknown meanwhile, not unavailable: reading a missing statistic is not a failed read.
- **Statistic is not an energy statistic for (heat pump):** the statistic's unit is not an energy unit, for example
  power in W. Map an energy statistic instead, or restore the energy unit of the source. If a sensor's unit changes to a
  non-energy unit, Home Assistant stops writing its statistics. It keeps the energy unit in the metadata until you fix
  the statistics (Settings, Tools, Statistics). So you first see "Statistic stopped updating" after 2 hours, not this
  issue.
- **Statistic has no running sum for (heat pump):** the statistic only has a mean (or similar), so energy changes cannot
  be calculated. Map a statistic with a running sum, such as a total increasing energy sensor.
- **Statistic stopped updating for (heat pump):** the statistic has had no new statistics for more than 2 hours. The
  issue shows its last statistics time. Check the device or integration behind it. Until it reports again, every period
  of that service or Overall ends at that time (its other counters are cut there too), and is unknown when that time is
  before today.
- **Statistic has no recent statistics for (heat pump):** the statistic has had no statistics today or in the last
  3 hours, so there is no last statistics time to show. Check the device or integration behind it, and that it still
  records statistics. The sensors of that service or Overall are unknown until it reports.

The checks run in this order, and a statistic is reported under the first problem that applies: missing, not an energy
statistic, no running sum, stopped. The statistics metadata is read at every update, so a statistic that is renamed,
changes its unit or exists again is noticed at the next check. Until Home Assistant has read the metadata once, nothing
is classified and no issue is raised, and only the issues of statistics that are no longer mapped are removed. A
statistic whose read failed is not reported as stopped.

### External statistics must be at most 2 hours behind

A statistic imported by another integration (an external statistic) has only hourly statistics, and the check uses its
last hourly statistic. It must be at most 2 hours behind. One that is routinely later (for example a utility import that
arrives a day late) raises "Statistic stopped updating". It ends every period of its service or Overall at its last
hourly statistic, leaving them unknown when that is before today, and the daily points and the current month's point are
missing too. Map statistics that are kept up to date instead.

### A statistic restarts at 0

When a mapped statistic restarts at 0 and a gap follows (no earlier 5-minute statistic remains after a long outage), the
first 5-minute change after the gap equals its whole running sum instead of the energy used. This is rare. It appears as
an unusually large energy in the periods that include it. If a figure looks wrong, repair the statistic's history with
Home Assistant's statistics tools (this integration never changes statistics).

### Sensors are unavailable

After a load or reload every sensor of the entry is unavailable until the first update has finished. The duration of
that update is in the diagnostics (see below). If it stops at an unexpected error, Home Assistant logs the error and the
next 5-minute update tries again.

After that, a sensor is unavailable while a statistics read that its value needs has failed (see [Unknown or
unavailable](docs/calculation.md#unknown-or-unavailable)). The sensors that do not need that read stay available. Each
failure is logged once, at info level, when the read fails or its error changes, and once when it works again, for
example:

```
Statistics read 'month' failed: RuntimeError: database busy
Statistics read 'month' works again
```

The name is the read: `month`, `day`, `hour` or `5minute` (a table of statistics), `metadata`, `first_hours` or
`boundaries` (the season boundaries). Home Assistant logs only warnings and errors by default, so to see these lines set
the log level of the integration to info, for example in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.heatpump_efficiency: info
```

The sensors return at the first update at which the read succeeds. If a read keeps failing, the error in the line and
the last error of every read in the diagnostics (see below) tell why.

### Diagnostics

Download diagnostics from the entry's menu (Settings, Devices & services, the heat pump entry, the three dots, Download
diagnostics). They hold:

- the options, the metadata of the mapped statistics, the season dates, and per table the `windows` of its last read
  (the completed days have one window for each part of the history that is read);
- the cached energies of every period, the boundary reads of the seasons (instant, readings, reasons, first hours,
  read time) and the season points;
- the defrost statistics per service with their start, first statistics hours and baselines, and the defrost energy, the
  uncorrected efficiency and `defrost_since` of each period and season of a corrected service;
- the statistics whose first-hours read failed at the last attempt, and the last error of every read;
- `timings`: for the first update after the load (`first_update`) and the latest one (`last_update`), the total
  duration in `seconds` and `reads`, every statistics read with its `table`, `window`, number of `statistics` and
  `rows`, duration in `seconds` and whether it `failed`. A duration includes the wait for the recorder. The total
  also includes the metadata read and the calculation, so it can be more than the sum of the reads. An update without
  a total is still running or was stopped by an error.

Nothing in it is redacted, because it holds no secrets; it does contain your statistic IDs. Attach it when you report
a problem.

## Documentation

- [docs/calculation.md](docs/calculation.md): for readers who want to know exactly how a figure is calculated.
- [docs/architecture.md](docs/architecture.md): for anyone who reads or changes the code.
- [docs/development.md](docs/development.md): for contributors, with the checks, tests, CI and brand script.

## License

MIT, see [LICENSE](LICENSE).
