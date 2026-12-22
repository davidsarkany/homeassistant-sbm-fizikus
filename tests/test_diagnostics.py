"""Tests of the diagnostics of SBM Fizikus."""

from datetime import timedelta
import json
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
import pytest

from homeassistant.components.diagnostics import REDACTED
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry

from custom_components.sbm_fizikus.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import (
    APARTMENT_ID,
    APARTMENT_NAME,
    PWHASH,
    USERNAME,
    SbmStub,
    setup_integration,
)


async def test_diagnostics(
    hass: HomeAssistant, sbm: SbmStub, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    # The names help to match the entities, so they stay.
    assert diagnostics["entry"]["title"] == APARTMENT_NAME
    assert diagnostics["entry"]["data"] == {
        "username": REDACTED,
        "pwhash": REDACTED,
        "apartment_id": APARTMENT_ID,
    }
    assert diagnostics["last_update_success"] is True
    assert diagnostics["last_error"] is None
    apartment_data = diagnostics["apartment_data"]
    assert apartment_data["name"] == APARTMENT_NAME
    assert apartment_data["operationMode"] == 0
    assert [thermostat["name"] for thermostat in apartment_data["thermostats"]] == [
        "living-room",
        "child-room-2",
        "child-room-1",
        "bedroom",
    ]
    # No outdoor sensor is enabled, so the outdoor weather was not fetched.
    assert diagnostics["outdoor"] == {
        "last_update_success": True,
        "last_error": None,
        "data": None,
    }
    dumped = json.dumps(diagnostics, default=str)
    for secret in [PWHASH, USERNAME]:
        assert secret not in dumped


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_diagnostics_with_outdoor_weather(
    hass: HomeAssistant, sbm: SbmStub, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    assert diagnostics["outdoor"] == {
        "last_update_success": True,
        "last_error": None,
        "data": {
            "building_id": 24,
            "outdoor_temperature": 19.9,
            "outdoor_humidity": 49.9,
        },
    }
    # The address of the building is left out.
    assert "Teszt utca" not in json.dumps(diagnostics, default=str)


async def test_diagnostics_show_the_last_error(
    hass: HomeAssistant, sbm: SbmStub, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)
    coordinator = config_entry.runtime_data.coordinator
    sbm.queue("get_apartment_data", status=503, text=f"No answer for {USERNAME}")
    await coordinator.async_refresh()

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    error = {
        "type": "SbmApiError",
        "message": (
            "SBM request get_apartment_data failed with status "
            f"503 (Service Unavailable): No answer for {REDACTED}"
        ),
    }
    assert diagnostics["last_update_success"] is False
    assert diagnostics["last_error"] == error

    # It stays after the recovery, which last_update_success tells.
    await coordinator.async_refresh()

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    assert diagnostics["last_update_success"] is True
    assert diagnostics["last_error"] == error


@pytest.mark.usefixtures("sbm")
async def test_diagnostics_leave_out_the_text_of_an_unexpected_error(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)
    coordinator = config_entry.runtime_data.coordinator
    with patch.object(
        coordinator.client, "async_get_apartment_data", side_effect=KeyError("secret")
    ):
        await coordinator.async_refresh()

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    assert diagnostics["last_error"] == {"type": "KeyError", "message": None}


async def test_diagnostics_show_when_the_building_was_checked(
    hass: HomeAssistant,
    sbm: SbmStub,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    sbm.queue("get_building_data", status=503)
    await setup_integration(hass, config_entry)
    coordinator = config_entry.runtime_data.coordinator

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    assert diagnostics["building_checked"] is None

    freezer.tick(timedelta(minutes=2))
    checked = dt_util.utcnow()
    await coordinator.async_refresh()
    # A later check that fails does not change it.
    freezer.tick(timedelta(minutes=10))
    sbm.queue("get_building_data", status=503)
    await coordinator.async_refresh()

    diagnostics = await async_get_config_entry_diagnostics(hass, config_entry)

    assert diagnostics["building_checked"] == checked
    assert sbm.operations.count("get_building_data") == 3
