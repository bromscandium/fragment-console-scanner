"""Async HTTP client for fragment.com."""

import asyncio
import json

import httpx

from fragment_gifts.config import BASE_URL, USER_AGENT
from fragment_gifts.parser import collection_slugs

RETRIES = 5


class RateLimited(Exception):
    """Fragment redirects to its home page when it throttles requests."""


class FragmentClient:
    def __init__(self, concurrency: int):
        self._http = httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=30, follow_redirects=True)
        self._slots = asyncio.Semaphore(concurrency)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self._http.aclose()

    async def _request(self, method: str, url: str, **kwargs) -> str:
        for attempt in range(RETRIES):
            try:
                async with self._slots:
                    response = await self._http.request(method, url, **kwargs)
                if response.history and response.url.path == "/" and httpx.URL(url).path != "/":
                    raise RateLimited()
                if response.status_code == 200:
                    return response.text
            except httpx.HTTPError:
                pass
            await asyncio.sleep(1.5 * (attempt + 1))
        return ""

    async def collections(self) -> list[str]:
        return collection_slugs(await self._request("GET", f"{BASE_URL}/gifts"))

    async def collection_page(self, collection: str, params: dict) -> str:
        return await self._request("GET", f"{BASE_URL}/gifts/{collection}", params=params)

    async def load_more(self, api: str, form: dict, offset: str) -> tuple[str, str]:
        """Next page via the site's `searchAuctions` API. Returns (body, foot) HTML."""
        data = {**form, "offset_id": offset, "method": "searchAuctions"}
        text = await self._request("POST", api, data=data, headers={"X-Requested-With": "XMLHttpRequest"})
        try:
            result = json.loads(text)
        except ValueError:
            return "", ""
        return result.get("body", ""), result.get("foot", "")
