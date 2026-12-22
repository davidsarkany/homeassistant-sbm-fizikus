"""Diagnostics of the SBM Fizikus integration."""

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import REDACTED, async_redact_data
from homeassistant.const import CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .api import SbmError
from .const import CONF_PWHASH
from .coordinator import SbmFizikusConfigEntry

# The hash is as good as the password for SBM. The token is never stored, it is only
# listed in case it ever shows up. The names of the apartment and the thermostats
# stay: they help to match the entities.
TO_REDACT = {CONF_PWHASH, CONF_USERNAME, "jwt_token", "token"}


def _describe_error(
    error: BaseException | None, username: str
) -> dict[str, str | None] | None:
    """Return the type and the text of the last error of a coordinator.

    The text only of the errors of the integration, which hold no credentials and no
    token. The username is replaced in case an answer of SBM names it.
    """
    if error is None:
        return None
    if isinstance(error.__cause__, SbmError):
        error = error.__cause__
    known = isinstance(error, (SbmError, HomeAssistantError))
    return {
        "type": type(error).__name__,
        "message": str(error).replace(username, REDACTED) if known else None,
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: SbmFizikusConfigEntry
) -> dict[str, Any]:
    """Return the config entry, the latest answer of SBM and the outdoor weather."""
    coordinator = entry.runtime_data.coordinator
    outdoor_coordinator = entry.runtime_data.outdoor_coordinator
    username = entry.data[CONF_USERNAME]
    return {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "last_update_success": coordinator.last_update_success,
        # It stays after a recovery: when the last update succeeded, it is an old one.
        "last_error": _describe_error(coordinator.last_exception, username),
        # Whether the system is switched off for the whole building (get_building_data),
        # and when SBM last answered that; None when it has not since the entry loaded.
        "building_off": coordinator.data.building_off,
        "building_checked": coordinator.building_checked,
        "apartment_data": async_redact_data(dict(coordinator.data.raw), TO_REDACT),
        # Only the parsed values: the answer of SBM has the address of the building.
        # The data is None while no outdoor sensor is enabled.
        "outdoor": {
            "last_update_success": outdoor_coordinator.last_update_success,
            "last_error": _describe_error(outdoor_coordinator.last_exception, username),
            "data": (
                None
                if outdoor_coordinator.data is None
                else asdict(outdoor_coordinator.data)
            ),
        },
    }
