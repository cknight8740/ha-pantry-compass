"""Config, re-authentication and options flows."""

from __future__ import annotations

from http import HTTPStatus

import pytest
from homeassistant import config_entries
from homeassistant.const import CONF_API_TOKEN, CONF_URL
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.pantry_compass.const import (
    CONF_SCAN_INTERVAL_MINUTES,
    CONF_VERIFY_SSL,
    DOMAIN,
)

from .conftest import TOKEN, URL

SUMMARY_URL = f"{URL}/api/v1/integrations/ha/summary"


async def _start(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )


async def test_user_flow_creates_entry(hass, aioclient_mock, summary):
    aioclient_mock.get(SUMMARY_URL, json=summary)
    result = await _start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_URL: f" {URL}/api/v1/ ", CONF_API_TOKEN: f" {TOKEN} ", CONF_VERIFY_SSL: True},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_URL: URL, CONF_API_TOKEN: TOKEN, CONF_VERIFY_SSL: True}


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (HTTPStatus.UNAUTHORIZED, "invalid_auth"),
        (HTTPStatus.FORBIDDEN, "missing_scope"),
        (HTTPStatus.BAD_GATEWAY, "cannot_connect"),
    ],
)
async def test_user_flow_errors(hass, aioclient_mock, status, error):
    aioclient_mock.get(SUMMARY_URL, status=status)
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_URL: URL, CONF_API_TOKEN: TOKEN, CONF_VERIFY_SSL: True}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}


async def test_duplicate_server_aborts(hass, aioclient_mock, summary):
    MockConfigEntry(domain=DOMAIN, unique_id=URL.lower(), data={}).add_to_hass(hass)
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_URL: URL, CONF_API_TOKEN: TOKEN, CONF_VERIFY_SSL: True}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth_updates_token(hass, aioclient_mock, summary):
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=URL.lower(),
        data={CONF_URL: URL, CONF_API_TOKEN: "pc_old", CONF_VERIFY_SSL: True},
    )
    entry.add_to_hass(hass)
    aioclient_mock.get(SUMMARY_URL, json=summary)
    aioclient_mock.get(f"{URL}/api/v1/shopping-lists", json=[])
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_TOKEN: "pc_new"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data[CONF_API_TOKEN] == "pc_new"


async def test_options_flow(hass, aioclient_mock, summary):
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=URL.lower(),
        data={CONF_URL: URL, CONF_API_TOKEN: TOKEN, CONF_VERIFY_SSL: True},
    )
    entry.add_to_hass(hass)
    aioclient_mock.get(SUMMARY_URL, json=summary)
    aioclient_mock.get(f"{URL}/api/v1/shopping-lists", json=[])
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL_MINUTES: 10}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SCAN_INTERVAL_MINUTES: 10}
