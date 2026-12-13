"""Polls Pantry Compass: one summary request plus one request per active shopping list."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CannotConnect, InvalidAuth, MissingScope, PantryCompassClient
from .const import CONF_SCAN_INTERVAL_MINUTES, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass
class PantryCompassData:
    summary: dict[str, Any]
    # None when the token lacks the `shopping` scope; then no to-do entities exist.
    shopping_lists: dict[str, dict[str, Any]] | None = field(default=None)


type PantryCompassConfigEntry = ConfigEntry[PantryCompassCoordinator]


class PantryCompassCoordinator(DataUpdateCoordinator[PantryCompassData]):
    """Fetches everything the entities show in one refresh."""

    config_entry: PantryCompassConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: PantryCompassConfigEntry,
        client: PantryCompassClient,
    ) -> None:
        minutes = entry.options.get(CONF_SCAN_INTERVAL_MINUTES)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes) if minutes else DEFAULT_SCAN_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> PantryCompassData:
        try:
            summary = await self.client.async_get_summary()
        except InvalidAuth as err:
            raise ConfigEntryAuthFailed("The API token was rejected") from err
        except MissingScope as err:
            raise ConfigEntryAuthFailed("The API token lacks the 'read' scope") from err
        except CannotConnect as err:
            raise UpdateFailed(f"Cannot reach Pantry Compass: {err}") from err

        lists: dict[str, dict[str, Any]] | None
        try:
            lists = {}
            for entry in await self.client.async_get_shopping_lists():
                detail = await self.client.async_get_shopping_list(entry["id"])
                lists[detail["id"]] = detail
        except MissingScope:
            lists = None
        except InvalidAuth as err:
            raise ConfigEntryAuthFailed("The API token was rejected") from err
        except CannotConnect as err:
            raise UpdateFailed(f"Cannot read shopping lists: {err}") from err
        return PantryCompassData(summary=summary, shopping_lists=lists)
