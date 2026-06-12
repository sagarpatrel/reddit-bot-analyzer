import asyncio
import json
from typing import Any

import httpx


HEADERS = {
    "User-Agent": "RedditInsightsBackend/1.0"
}

BASE_URLS = (
    "https://www.reddit.com",
    "https://old.reddit.com",
)
PAGE_SIZE = 100


def _print_response(label: str, payload: Any) -> None:
    print(f"{label}:")
    print(json.dumps(payload, indent=2, ensure_ascii=True))


async def _get_reddit_json(
    client: httpx.AsyncClient,
    path: str,
    params: dict[str, Any],
    label: str
) -> dict[str, Any] | None:
    last_status_code = None

    for base_url in BASE_URLS:
        url = f"{base_url}{path}"
        response = await client.get(url, headers=HEADERS, params=params)
        last_status_code = response.status_code

        print(f"{label} from {base_url}: status={response.status_code}")

        if response.status_code != 200:
            continue

        payload = response.json()
        _print_response(f"{label} payload from {base_url}", payload)
        return payload

    print(f"{label} failed on all base URLs. Last status={last_status_code}")
    return None


async def _fetch_listing(
    client: httpx.AsyncClient,
    username: str,
    listing_name: str
) -> list[dict[str, Any]]:
    after = None
    children: list[dict[str, Any]] = []
    seen_tokens: set[str] = set()

    while True:
        params = {
            "limit": PAGE_SIZE,
            "raw_json": 1
        }

        if after:
            if after in seen_tokens:
                break

            seen_tokens.add(after)
            params["after"] = after

        payload = await _get_reddit_json(
            client,
            f"/user/{username}/{listing_name}.json",
            params,
            f"Reddit {listing_name} response for {username}"
        )

        if not payload:
            break

        data = payload.get("data", {})
        page_children = data.get("children", [])

        if not page_children:
            break

        children.extend(page_children)

        after = data.get("after")

        if not after:
            break

    return children


async def fetch_user_data(username: str):
    async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
        about_payload = await _get_reddit_json(
            client,
            f"/user/{username}/about.json",
            {"raw_json": 1},
            f"Reddit about response for {username}"
        )

        if not about_payload:
            return None

        comments, posts = await asyncio.gather(
            _fetch_listing(client, username, "comments"),
            _fetch_listing(client, username, "submitted")
        )

    children = comments + posts
    children.sort(
        key=lambda item: item.get("data", {}).get("created_utc", 0),
        reverse=True
    )

    return {
        "kind": "Listing",
        "data": {
            "children": children
        }
    }
