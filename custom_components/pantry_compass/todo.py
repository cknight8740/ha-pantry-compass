"""Each active Pantry Compass shopping list as a Home Assistant to-do list.

Completing an item ticks it in Pantry Compass; turning ticked items into a purchase
stays in the app. Needs a token with the `shopping` scope; without it no lists appear.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import PantryCompassError
from .coordinator import PantryCompassConfigEntry, PantryCompassCoordinator
from .entity import PantryCompassEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PantryCompassConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new_lists() -> None:
        lists = coordinator.data.shopping_lists or {}
        new = [list_id for list_id in lists if list_id not in known]
        known.update(new)
        if new:
            async_add_entities(ShoppingListTodo(coordinator, list_id) for list_id in new)

    _add_new_lists()
    entry.async_on_unload(coordinator.async_add_listener(_add_new_lists))


def _item_summary(item: dict[str, Any]) -> str:
    return item.get("free_text") or item.get("product_name") or ""


def _to_todo(item: dict[str, Any]) -> TodoItem:
    checked = item.get("checked_at")
    return TodoItem(
        uid=item["id"],
        summary=_item_summary(item),
        status=TodoItemStatus.COMPLETED if checked else TodoItemStatus.NEEDS_ACTION,
        description=item.get("note") or None,
        completed=dt_util.parse_datetime(checked) if checked else None,
    )


class ShoppingListTodo(PantryCompassEntity, TodoListEntity):
    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
    )

    def __init__(self, coordinator: PantryCompassCoordinator, list_id: str) -> None:
        super().__init__(coordinator, f"shopping_list_{list_id}")
        self._list_id = list_id
        self._last_name: str | None = None

    @property
    def _list(self) -> dict[str, Any] | None:
        lists = self.coordinator.data.shopping_lists
        return lists.get(self._list_id) if lists else None

    @property
    def available(self) -> bool:
        return super().available and self._list is not None

    @property
    def name(self) -> str | None:
        # Keep the name while the list can't be read, so the entity isn't renamed.
        if sl := self._list:
            self._last_name = sl["name"]
        return self._last_name

    @property
    def todo_items(self) -> list[TodoItem] | None:
        sl = self._list
        return [_to_todo(i) for i in sl["items"]] if sl else None

    async def async_create_todo_item(self, item: TodoItem) -> None:
        await self._call(
            self.coordinator.client.async_add_item(
                self._list_id, item.summary or "", item.description or ""
            )
        )

    async def async_update_todo_item(self, item: TodoItem) -> None:
        current = next(
            (i for i in (self._list or {}).get("items", []) if i["id"] == item.uid), None
        )
        if current is None:
            raise HomeAssistantError("That item is no longer on the list")
        changes: dict[str, Any] = {
            "checked": item.status == TodoItemStatus.COMPLETED,
            "note": item.description or "",
        }
        if item.summary and item.summary != _item_summary(current):
            changes["free_text"] = item.summary
        await self._call(self.coordinator.client.async_update_item(item.uid or "", changes))

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        try:
            for uid in uids:
                await self._call(self.coordinator.client.async_delete_item(uid), refresh=False)
        finally:
            # Also after a failure partway: the items before it are already gone.
            await self.coordinator.async_request_refresh()

    async def _call(self, coro: Any, *, refresh: bool = True) -> None:
        try:
            await coro
        except PantryCompassError as err:
            raise HomeAssistantError(f"Pantry Compass refused the change: {err}") from err
        if refresh:
            await self.coordinator.async_request_refresh()
