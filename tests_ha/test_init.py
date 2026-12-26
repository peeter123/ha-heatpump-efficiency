"""Tests of the setup, the 5-minute refresh, the unload, the reload and the migration of an entry.

The statistics are synthetic (see ``helpers.py``): made-up statistic IDs written into the throwaway test recorder.
"""

from datetime import timedelta
import logging
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import async_capture_events, async_fire_time_changed

from custom_components.heatpump_efficiency import (
    async_migrate_entry,
    coordinator as coordinator_module,
    efficiency as eff,
    sensor_model,
)
from custom_components.heatpump_efficiency.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_STATE_CHANGED, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er, issue_registry as ir

from .helpers import (
    COOLING,
    HEATING,
    HOT_WATER,
    NOW,
    SEASONS,
    add_entry,
    add_history,
    entity_id_of,
    fire_tracker,
    setup_entry,
    start_entry,
    state_of,
)

DEFROST = "sensor.test_defrost_heat"


async def test_setup_creates_the_sensors_of_each_mapped_service(frozen_hass):
    """Setup loads the entry with four period sensors and a season sensor per mapped service, and no others."""
    hass = frozen_hass
    await add_history(hass, HEATING, COOLING)
    entry = add_entry(
        hass, {"heating": HEATING, "cooling": COOLING, "seasons": SEASONS}
    )

    await setup_entry(hass, entry)

    specs = sensor_model.sensor_specs(entry.entry_id, entry.options)
    assert len(specs) == 10  # Heating and Cooling: four periods and a season each
    registered = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert {e.unique_id for e in registered} == {s.unique_id for s in specs}
    for spec in specs:
        assert state_of(hass, entry, spec.service, spec.period) is not None
    assert entity_id_of(hass, entry, "hot_water", "today") is None
    assert entity_id_of(hass, entry, "overall", "today") is None


async def test_the_tracker_refreshes_every_five_minutes(frozen_hass, freezer):
    """The coordinator refreshes at second 30 of every fifth minute, and at no other time."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(hass, {"heating": HEATING})
    await setup_entry(hass, entry)
    coordinator = entry.runtime_data
    assert coordinator.engine_state.updated_at == NOW  # the first update after the load

    first = NOW + timedelta(seconds=30)  # 12:20:30
    await fire_tracker(hass, freezer, first)
    assert coordinator.engine_state.updated_at == first

    # Between two marks nothing is due.
    await fire_tracker(hass, freezer, NOW + timedelta(minutes=2))
    assert coordinator.engine_state.updated_at == first

    second = NOW + timedelta(minutes=5, seconds=30)  # 12:25:30
    await fire_tracker(hass, freezer, second)
    assert coordinator.engine_state.updated_at == second


async def test_unload_removes_the_entry_and_stops_the_refreshes(frozen_hass, freezer):
    """Unloading the entry cancels the tracker, so the coordinator is not refreshed any more."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(hass, {"heating": HEATING})
    await setup_entry(hass, entry)
    coordinator = entry.runtime_data

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.NOT_LOADED
    await fire_tracker(hass, freezer, NOW + timedelta(minutes=5, seconds=30))
    assert coordinator.engine_state.updated_at == NOW


async def test_an_options_change_reloads_the_entry(frozen_hass):
    """Saving new options in the options flow reloads the entry, which then has the sensors of the new mapping."""
    hass = frozen_hass
    await add_history(hass, HEATING, COOLING)
    entry = add_entry(hass, {"heating": HEATING})
    await setup_entry(hass, entry)
    before = entry.runtime_data
    assert entity_id_of(hass, entry, "cooling", "today") is None

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"heating": HEATING, "cooling": COOLING}
    )
    # The reloaded entry's first update is a background task.
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert dict(entry.options) == {"heating": HEATING, "cooling": COOLING}
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data is not before
    assert entity_id_of(hass, entry, "cooling", "today") is not None
    assert state_of(hass, entry, "heating", "today") is not None


def states_of(hass, entry):
    """The state of every sensor of the entry, by service and period."""
    return {
        (spec.service, spec.period): state_of(
            hass, entry, spec.service, spec.period
        ).state
        for spec in sensor_model.sensor_specs(entry.entry_id, entry.options)
    }


async def test_setup_does_not_wait_for_a_slow_recorder(frozen_hass, held_reads):
    """Scenario "Setup while the recorder is slow": loaded with its sensors, then the figures, without another update."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(hass, {"heating": HEATING})

    await start_entry(hass, entry)
    await held_reads.reached.wait()

    coordinator = entry.runtime_data
    assert coordinator.data is None
    assert set(states_of(hass, entry).values()) == {STATE_UNAVAILABLE}

    held_reads.released.set()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert coordinator.engine_state.updated_at == NOW
    # One update so far: under the frozen clock a second one would have the same time.
    assert coordinator.engine_state.first_update is coordinator.engine_state.last_update
    for period in eff.PERIODS:
        shown = state_of(hass, entry, "heating", period).state
        assert float(shown) == pytest.approx(3.0), period


async def test_every_sensor_is_unavailable_before_the_first_result(
    frozen_hass, held_reads
):
    """Scenario "Before the first result": period and season sensors are unavailable, none unknown."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(
        hass, {"heating": HEATING, "hot_water": HOT_WATER, "seasons": SEASONS}
    )

    await start_entry(hass, entry)
    await held_reads.reached.wait()

    shown = states_of(hass, entry)
    assert ("heating", "heating_season") in shown
    assert set(shown.values()) == {STATE_UNAVAILABLE}, shown


async def test_a_period_not_begun_is_unknown_after_the_first_result(
    frozen_hass, held_reads
):
    """Scenario "Unknown after the first result": unavailable first, unknown once every read has worked."""
    hass = frozen_hass
    # History from today 09:00: every period starts at the next day start and so has not begun.
    await add_history(hass, HEATING, first=NOW.replace(hour=9, minute=0))
    entry = add_entry(hass, {"heating": HEATING})

    await start_entry(hass, entry)
    await held_reads.reached.wait()
    assert set(states_of(hass, entry).values()) == {STATE_UNAVAILABLE}

    held_reads.released.set()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert all(e is None for e in entry.runtime_data.engine_state.errors.values())
    for period in eff.PERIODS:
        assert state_of(hass, entry, "heating", period).state == STATE_UNKNOWN, period


async def test_a_five_minute_update_waits_for_the_first_update(
    frozen_hass, freezer, held_reads
):
    """Scenario "Five-minute update during the first update": it starts only after the first update has finished."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(hass, {"heating": HEATING})
    real_update = coordinator_module.async_update
    updates = []

    async def update(state, mapping, reader, now, tz):
        updates.append(("start", now))
        result = await real_update(state, mapping, reader, now, tz)
        updates.append(("end", now))
        return result

    with patch.object(coordinator_module, "async_update", update):
        await start_entry(hass, entry)
        await held_reads.reached.wait()

        mark = NOW + timedelta(seconds=30)
        freezer.move_to(mark)
        # Not fire_tracker: it waits for the background tasks, and they are held.
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert updates == [("start", NOW)]

        held_reads.released.set()
        await hass.async_block_till_done(wait_background_tasks=True)

    assert updates == [("start", NOW), ("end", NOW), ("start", mark), ("end", mark)]


async def test_unload_during_the_first_update_stops_it(frozen_hass, held_reads):
    """Scenario "Unloaded during the first update": no sensor state is written and no repair issue created afterwards."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    # A missing statistic, for which a finished update would create a repair issue.
    missing = {
        "output": HEATING["output"],
        "electricity": ["test:missing_electricity"],
    }
    entry = add_entry(hass, {"heating": missing})
    await start_entry(hass, entry)
    await held_reads.reached.wait()
    coordinator = entry.runtime_data

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    changes = async_capture_events(hass, EVENT_STATE_CHANGED)

    held_reads.released.set()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert entry.state is ConfigEntryState.NOT_LOADED
    assert coordinator.data is None
    assert coordinator.engine_state.updated_at is None
    assert not [e for e in changes if e.data["entity_id"].startswith("sensor.")]
    assert not [domain for domain, _ in ir.async_get(hass).issues if domain == DOMAIN]


async def test_an_unexpected_error_in_the_first_update_is_retried(
    frozen_hass, freezer, caplog
):
    """The entry stays loaded with unavailable sensors, and the next 5-minute update recovers."""
    hass = frozen_hass
    await add_history(hass, HEATING)
    entry = add_entry(hass, {"heating": HEATING})
    real_update = coordinator_module.async_update
    updates = []

    async def update(*args):
        updates.append(args)
        if len(updates) == 1:
            raise RuntimeError("unexpected")
        return await real_update(*args)

    with patch.object(coordinator_module, "async_update", update):
        await setup_entry(hass, entry)

        assert entry.state is ConfigEntryState.LOADED
        assert set(states_of(hass, entry).values()) == {STATE_UNAVAILABLE}
        assert [
            r.getMessage()
            for r in caplog.records
            if r.name == coordinator_module.__name__ and r.levelno >= logging.ERROR
        ] == [f"Unexpected error fetching {entry.runtime_data.name} data"]

        await fire_tracker(hass, freezer, NOW + timedelta(seconds=30))

    for period in eff.PERIODS:
        shown = state_of(hass, entry, "heating", period).state
        assert float(shown) == pytest.approx(3.0), period


@pytest.mark.parametrize(
    ("minor_version", "stored", "migrated"),
    [
        pytest.param(
            1,
            {"heating": HEATING, "planned": {"defrost_heat": DEFROST}},
            {"heating": {**HEATING, "defrost_heat": [DEFROST]}, "seasons": SEASONS},
            id="minor_1",
        ),
        pytest.param(
            2,
            {
                "heating": HEATING,
                "seasons": SEASONS,
                "planned": {"defrost_heat": DEFROST},
            },
            {"heating": {**HEATING, "defrost_heat": [DEFROST]}, "seasons": SEASONS},
            id="minor_2",
        ),
        pytest.param(
            3,
            {
                "heating": HEATING,
                "seasons": SEASONS,
                "planned": {"price_source": "sensor.test_price"},
            },
            {"heating": HEATING, "seasons": SEASONS},
            id="minor_3",
        ),
    ],
)
async def test_an_entry_of_an_earlier_minor_version_is_migrated_on_setup(
    utc_hass, minor_version, stored, migrated
):
    """Setup migrates an entry of minor version 1, 2 or 3 to 4 and loads it with the migrated options."""
    hass = utc_hass
    # pytest-homeassistant 2026.11.2 common.py async_test_home_assistant sets the latitude to 32.87336, north of the
    # equator, so a missing season section gets the northern defaults, which are SEASONS (seasons.py default_seasons).
    assert hass.config.latitude > 0
    entry = add_entry(hass, stored, minor_version=minor_version)

    await setup_entry(hass, entry)

    assert entry.version == 1
    assert entry.minor_version == 4
    assert dict(entry.options) == migrated


@pytest.mark.parametrize(
    ("version", "minor_version"),
    [pytest.param(2, 1, id="other_major_version"), pytest.param(1, 4, id="current")],
)
async def test_the_migration_leaves_other_entries_alone(
    utc_hass, version, minor_version
):
    """An entry that is not of major version 1 with a lower minor version keeps its options and versions."""
    hass = utc_hass
    stored = {"heating": HEATING, "planned": {"defrost_heat": DEFROST}}
    entry = add_entry(hass, stored, version=version, minor_version=minor_version)

    assert await async_migrate_entry(hass, entry)

    assert entry.version == version
    assert entry.minor_version == minor_version
    assert dict(entry.options) == stored
