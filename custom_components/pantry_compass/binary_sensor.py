"""Backup overdue: on when the newest backup is older than 36 hours or missing."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PantryCompassConfigEntry, PantryCompassCoordinator
from .entity import PantryCompassEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PantryCompassConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([BackupOverdueSensor(entry.runtime_data)])


class BackupOverdueSensor(PantryCompassEntity, BinarySensorEntity):
    _attr_translation_key = "backup_overdue"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: PantryCompassCoordinator) -> None:
        super().__init__(coordinator, "backup_overdue")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.summary["backup"]["overdue"])
