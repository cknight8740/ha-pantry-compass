"""Setup, entities and the to-do list against a mocked Pantry Compass API."""

from __future__ import annotations

from http import HTTPStatus
from unittest.mock import patch

import pytest
from homeassistant.components.todo import DOMAIN as TODO_DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_API_TOKEN, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pantry_compass.const import CONF_VERIFY_SSL, DOMAIN

from .conftest import LISTS, TOKEN, URL

API = f"{URL}/api/v1"


def _mock_api(aioclient_mock: AiohttpClientMocker, summary, list_detail, *, shopping=True):
    aioclient_mock.get(f"{API}/integrations/ha/summary", json=summary)
    if shopping:
        aioclient_mock.get(f"{API}/shopping-lists", json=LISTS)
        aioclient_mock.get(f"{API}/shopping-lists/list-1", json=list_detail)
    else:
        aioclient_mock.get(f"{API}/shopping-lists", status=HTTPStatus.FORBIDDEN)


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=URL,
        data={CONF_URL: URL, CONF_API_TOKEN: TOKEN, CONF_VERIFY_SSL: True},
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_sensors(hass, aioclient_mock, summary, list_detail):
    _mock_api(aioclient_mock, summary, list_detail)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.LOADED

    expired = hass.states.get("sensor.pantry_compass_expired_items")
    assert expired.state == "1"
    assert expired.attributes["items"] == [
        {"product_name": "Rice", "location_name": "Pantry", "expires_on": "2026-12-10"}
    ]
    assert (
        hass.states.get("sensor.pantry_compass_expiring_soon").attributes["expiring_until"]
        == "2026-12-20"
    )
    assert hass.states.get("sensor.pantry_compass_below_minimum").state == "1"
    food = hass.states.get("sensor.pantry_compass_days_of_food")
    assert float(food.state) == pytest.approx(12.4)
    assert food.attributes["estimate"] is True
    assert food.attributes["unit_of_measurement"] == "days"
    assert "device_class" not in food.attributes
    assert hass.states.get("sensor.pantry_compass_days_of_water").state == "unknown"
    assert hass.states.get("sensor.pantry_compass_shopping_items_open").state == "1"
    assert hass.states.get("sensor.pantry_compass_notifications").state == "3"
    assert hass.states.get("sensor.pantry_compass_last_backup").state == "2026-12-12T03:00:00+00:00"
    assert hass.states.get("binary_sensor.pantry_compass_backup_overdue").state == "off"

    # Every request carried the token.
    for call in aioclient_mock.mock_calls:
        assert call[3]["Authorization"] == f"Bearer {TOKEN}"


async def test_todo_items(hass, aioclient_mock, summary, list_detail):
    _mock_api(aioclient_mock, summary, list_detail)
    await _setup(hass)
    state = hass.states.get("todo.pantry_compass_groceries")
    assert state.state == "1"  # incomplete items

    result = await hass.services.async_call(
        TODO_DOMAIN,
        "get_items",
        {},
        target={"entity_id": "todo.pantry_compass_groceries"},
        blocking=True,
        return_response=True,
    )
    items = result["todo.pantry_compass_groceries"]["items"]
    assert [(i["summary"], i["status"]) for i in items] == [
        ("Oat milk", "needs_action"),
        ("Black beans can", "completed"),
    ]
    assert items[1]["description"] == "low sodium"


async def test_todo_add_complete_delete(hass, aioclient_mock, summary, list_detail):
    _mock_api(aioclient_mock, summary, list_detail)
    aioclient_mock.post(f"{API}/shopping-lists/list-1/items", json={}, status=201)
    aioclient_mock.patch(f"{API}/shopping-items/item-1", json={})
    aioclient_mock.delete(f"{API}/shopping-items/item-2", status=204)
    await _setup(hass)
    target = {"entity_id": "todo.pantry_compass_groceries"}

    await hass.services.async_call(
        TODO_DOMAIN, "add_item", {"item": "Eggs"}, target=target, blocking=True
    )
    post = [c for c in aioclient_mock.mock_calls if c[0] == "POST"]
    assert post[-1][2] == {"free_text": "Eggs", "note": ""}

    await hass.services.async_call(
        TODO_DOMAIN,
        "update_item",
        {"item": "item-1", "status": "completed"},
        target=target,
        blocking=True,
    )
    patch = [c for c in aioclient_mock.mock_calls if c[0] == "PATCH"]
    assert patch[-1][2] == {"checked": True, "note": ""}

    await hass.services.async_call(
        TODO_DOMAIN,
        "update_item",
        {"item": "item-1", "rename": "Oat milk x2"},
        target=target,
        blocking=True,
    )
    patch = [c for c in aioclient_mock.mock_calls if c[0] == "PATCH"]
    assert patch[-1][2]["free_text"] == "Oat milk x2"

    await hass.services.async_call(
        TODO_DOMAIN, "remove_item", {"item": "Black beans can"}, target=target, blocking=True
    )
    assert any(c[0] == "DELETE" for c in aioclient_mock.mock_calls)


async def test_no_shopping_scope_means_no_todo(hass, aioclient_mock, summary, list_detail):
    _mock_api(aioclient_mock, summary, list_detail, shopping=False)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.pantry_compass_expired_items") is not None
    assert not hass.states.async_entity_ids(TODO_DOMAIN)


async def test_unreadable_list_leaves_the_rest_available(
    hass, aioclient_mock, summary, list_detail, caplog
):
    _mock_api(aioclient_mock, summary, list_detail)
    entry = await _setup(hass)
    assert hass.states.get("todo.pantry_compass_groceries").state == "1"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{API}/integrations/ha/summary", json=summary)
    aioclient_mock.get(
        f"{API}/shopping-lists", json=[*LISTS, {**LISTS[0], "id": "list-2", "name": "Hardware"}]
    )
    aioclient_mock.get(f"{API}/shopping-lists/list-1", status=HTTPStatus.INTERNAL_SERVER_ERROR)
    aioclient_mock.get(
        f"{API}/shopping-lists/list-2", json={**list_detail, "id": "list-2", "name": "Hardware"}
    )
    for _ in range(2):
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()

    assert hass.states.get("sensor.pantry_compass_expired_items").state == "1"
    assert hass.states.get("todo.pantry_compass_hardware").state == "1"
    groceries = hass.states.get("todo.pantry_compass_groceries")
    assert groceries.state == "unavailable"
    assert groceries.attributes["friendly_name"] == "Pantry Compass Groceries"
    assert caplog.text.count("Cannot read shopping list list-1") == 1


async def test_unreadable_list_index_keeps_sensors(hass, aioclient_mock, summary):
    aioclient_mock.get(f"{API}/integrations/ha/summary", json=summary)
    aioclient_mock.get(f"{API}/shopping-lists", status=HTTPStatus.INTERNAL_SERVER_ERROR)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.pantry_compass_expired_items").state == "1"


async def test_delete_failing_partway_still_refreshes(hass, aioclient_mock, summary, list_detail):
    _mock_api(aioclient_mock, summary, list_detail)
    aioclient_mock.delete(f"{API}/shopping-items/item-1", status=204)
    aioclient_mock.delete(f"{API}/shopping-items/item-2", status=HTTPStatus.INTERNAL_SERVER_ERROR)
    entry = await _setup(hass)
    with (
        patch.object(entry.runtime_data, "async_request_refresh") as refresh,
        pytest.raises(HomeAssistantError),
    ):
        await hass.services.async_call(
            TODO_DOMAIN,
            "remove_item",
            {"item": ["item-1", "item-2"]},
            target={"entity_id": "todo.pantry_compass_groceries"},
            blocking=True,
        )
    refresh.assert_awaited_once()


async def test_rejected_token_starts_reauth(hass, aioclient_mock):
    aioclient_mock.get(f"{API}/integrations/ha/summary", status=HTTPStatus.UNAUTHORIZED)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert [f["context"]["source"] for f in flows] == ["reauth"]


async def test_unreachable_server_retries(hass, aioclient_mock):
    aioclient_mock.get(f"{API}/integrations/ha/summary", status=HTTPStatus.BAD_GATEWAY)
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_RETRY
