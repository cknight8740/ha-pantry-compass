"""Fixtures. All data is synthetic."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

pytest_plugins = "pytest_homeassistant_custom_component"

URL = "https://pantry.example.ts.net"
TOKEN = "pc_testtoken_0123456789abcdefghijklmnopqrstuv"

SUMMARY: dict[str, Any] = {
    "version": "0.7.0-dev",
    "as_of": "2026-12-13",
    "inventory": {
        "expiring_until": "2026-12-20",
        "expired": {
            "count": 1,
            "items": [
                {"product_name": "Rice", "location_name": "Pantry", "expires_on": "2026-12-10"}
            ],
        },
        "expiring": {"count": 2, "items": []},
        "unknown_expiry": {"count": 0, "items": []},
        "below_minimum": {
            "count": 1,
            "items": [{"product_name": "Salt", "location_name": "Pantry", "expires_on": None}],
        },
    },
    "preparedness": {
        "estimate": True,
        "scope": "shelf_stable",
        "days_of_food": "12.40",
        "days_of_water": None,
    },
    "shopping_lists": [{"id": "list-1", "name": "Groceries", "open_items": 1, "checked_items": 1}],
    "notifications": 3,
    "backup": {"last_backup_at": "2026-12-12T03:00:00Z", "overdue": False},
}

LISTS = [
    {"id": "list-1", "name": "Groceries", "status": "active", "open_items": 1, "checked_items": 1}
]

LIST_DETAIL: dict[str, Any] = {
    **LISTS[0],
    "items": [
        {
            "id": "item-1",
            "list_id": "list-1",
            "product_id": None,
            "product_name": None,
            "free_text": "Oat milk",
            "quantity": None,
            "unit": "",
            "reason": "manual",
            "note": "",
            "checked_at": None,
            "in_draft_purchase_id": None,
            "warning": None,
        },
        {
            "id": "item-2",
            "list_id": "list-1",
            "product_id": "p-1",
            "product_name": "Black beans can",
            "free_text": "",
            "quantity": "2.0000",
            "unit": "ea",
            "reason": "below_minimum",
            "note": "low sodium",
            "checked_at": "2026-12-12T18:00:00Z",
            "in_draft_purchase_id": None,
            "warning": None,
        },
    ],
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def summary() -> dict[str, Any]:
    return deepcopy(SUMMARY)


@pytest.fixture
def list_detail() -> dict[str, Any]:
    return deepcopy(LIST_DETAIL)
