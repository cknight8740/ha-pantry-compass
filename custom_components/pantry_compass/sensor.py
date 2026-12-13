"""Sensors from the Pantry Compass summary."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import PantryCompassConfigEntry, PantryCompassData
from .entity import PantryCompassEntity


def _alert_count(group: str) -> Callable[[PantryCompassData], Any]:
    return lambda d: d.summary["inventory"][group]["count"]


def _alert_items(group: str) -> Callable[[PantryCompassData], dict[str, Any]]:
    def attrs(d: PantryCompassData) -> dict[str, Any]:
        inventory = d.summary["inventory"]
        items = [
            {k: v for k, v in item.items() if v is not None} for item in inventory[group]["items"]
        ]
        result: dict[str, Any] = {"items": items}
        if group == "expiring":
            result["expiring_until"] = inventory["expiring_until"]
        return result

    return attrs


def _days(kind: str) -> Callable[[PantryCompassData], Any]:
    def value(d: PantryCompassData) -> float | None:
        raw = d.summary["preparedness"][f"days_of_{kind}"]
        return None if raw is None else float(raw)

    return value


def _preparedness_attrs(d: PantryCompassData) -> dict[str, Any]:
    prep = d.summary["preparedness"]
    return {"estimate": prep["estimate"], "scope": prep["scope"]}


def _last_backup(d: PantryCompassData) -> datetime | None:
    raw = d.summary["backup"]["last_backup_at"]
    return dt_util.parse_datetime(raw) if raw else None


def _open_items(d: PantryCompassData) -> int:
    return sum(sl["open_items"] for sl in d.summary["shopping_lists"])


@dataclass(frozen=True, kw_only=True)
class PantryCompassSensorDescription(SensorEntityDescription):
    value_fn: Callable[[PantryCompassData], Any]
    attrs_fn: Callable[[PantryCompassData], dict[str, Any]] | None = None


SENSORS: tuple[PantryCompassSensorDescription, ...] = (
    PantryCompassSensorDescription(
        key="expired",
        translation_key="expired",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_alert_count("expired"),
        attrs_fn=_alert_items("expired"),
    ),
    PantryCompassSensorDescription(
        key="expiring",
        translation_key="expiring",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_alert_count("expiring"),
        attrs_fn=_alert_items("expiring"),
    ),
    PantryCompassSensorDescription(
        key="unknown_expiry",
        translation_key="unknown_expiry",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_alert_count("unknown_expiry"),
        attrs_fn=_alert_items("unknown_expiry"),
    ),
    PantryCompassSensorDescription(
        key="below_minimum",
        translation_key="below_minimum",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_alert_count("below_minimum"),
        attrs_fn=_alert_items("below_minimum"),
    ),
    PantryCompassSensorDescription(
        key="days_of_food",
        translation_key="days_of_food",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_days("food"),
        attrs_fn=_preparedness_attrs,
    ),
    PantryCompassSensorDescription(
        key="days_of_water",
        translation_key="days_of_water",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_days("water"),
        attrs_fn=_preparedness_attrs,
    ),
    PantryCompassSensorDescription(
        key="shopping_open_items",
        translation_key="shopping_open_items",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_open_items,
    ),
    PantryCompassSensorDescription(
        key="notifications",
        translation_key="notifications",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.summary["notifications"],
    ),
    PantryCompassSensorDescription(
        key="last_backup",
        translation_key="last_backup",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_last_backup,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PantryCompassConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(PantryCompassSensor(coordinator, d) for d in SENSORS)


class PantryCompassSensor(PantryCompassEntity, SensorEntity):
    entity_description: PantryCompassSensorDescription

    def __init__(self, coordinator: Any, description: PantryCompassSensorDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)
