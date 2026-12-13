"""Small async client for the Pantry Compass API.

Pantry Compass is reached with an API token (`Authorization: Bearer pc_...`). The
`read` scope gives the summary; the `shopping` scope gives shopping lists and items.
"""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import REQUEST_TIMEOUT_SECONDS

API_PREFIX = "/api/v1"


class PantryCompassError(Exception):
    """Base error."""


class CannotConnect(PantryCompassError):
    """The server could not be reached or answered with an unexpected error."""


class InvalidAuth(PantryCompassError):
    """The token is unknown or revoked (401)."""


class MissingScope(PantryCompassError):
    """The token is valid but lacks the scope this call needs (403)."""


def normalise_url(url: str) -> str:
    """Strip whitespace, trailing slashes and a pasted /api/v1 suffix."""
    url = url.strip().rstrip("/")
    url = url.removesuffix(API_PREFIX)
    return url


class PantryCompassClient:
    """Calls the endpoints Home Assistant needs, and nothing else."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str,
        token: str,
        *,
        verify_ssl: bool = True,
    ) -> None:
        self._session = session
        self._base = normalise_url(base_url) + API_PREFIX
        self._headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        self._ssl: bool | None = None if verify_ssl else False

    async def _request(self, method: str, path: str, *, json: dict[str, Any] | None = None) -> Any:
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT_SECONDS):
                async with self._session.request(
                    method,
                    self._base + path,
                    headers=self._headers,
                    json=json,
                    ssl=self._ssl,
                ) as response:
                    if response.status == 401:
                        raise InvalidAuth
                    if response.status == 403:
                        raise MissingScope
                    if response.status == 204:
                        return None
                    if response.status >= 400:
                        raise CannotConnect(f"HTTP {response.status} from {path}")
                    return await response.json()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise CannotConnect(str(err) or type(err).__name__) from err

    async def async_get_summary(self) -> dict[str, Any]:
        return await self._request("GET", "/integrations/ha/summary")

    async def async_get_shopping_lists(self) -> list[dict[str, Any]]:
        return await self._request("GET", "/shopping-lists")

    async def async_get_shopping_list(self, list_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/shopping-lists/{list_id}")

    async def async_add_item(self, list_id: str, text: str, note: str = "") -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/shopping-lists/{list_id}/items",
            json={"free_text": text, "note": note},
        )

    async def async_update_item(self, item_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        return await self._request("PATCH", f"/shopping-items/{item_id}", json=changes)

    async def async_delete_item(self, item_id: str) -> None:
        await self._request("DELETE", f"/shopping-items/{item_id}")
