"""Base entity: one device per Pantry Compass server."""

from __future__ import annotations

from homeassistant.const import CONF_URL
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import PantryCompassCoordinator


class PantryCompassEntity(CoordinatorEntity[PantryCompassCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: PantryCompassCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Pantry Compass",
            manufacturer="Pantry Compass",
            entry_type=DeviceEntryType.SERVICE,
            sw_version=coordinator.data.summary.get("version"),
            configuration_url=entry.data[CONF_URL],
        )
