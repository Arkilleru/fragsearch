import time

import requests

from parser.config import settings

API_URL = "https://api.vk.com/method"
REQUEST_DELAY = 0.34
MAX_RETRIES = 5


class VKAPIError(Exception):
    pass


def _call(method: str, params: dict) -> dict:
    params = {
        **params,
        "access_token": settings.vk_token,
        "v": settings.vk_api_version,
    }
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(f"{API_URL}/{method}", params=params, timeout=10)
            response.raise_for_status()
            payload = response.json()
        except requests.exceptions.RequestException as exc:
            if attempt == MAX_RETRIES - 1:
                raise VKAPIError(f"{method}: сетевая ошибка после {MAX_RETRIES} попыток: {exc}")
            time.sleep(REQUEST_DELAY * (attempt + 2))
            continue

        if "error" in payload:
            error = payload["error"]
            code = error.get("error_code")
            if code in (6, 9, 29):
                time.sleep(REQUEST_DELAY * (attempt + 2))
                continue
            raise VKAPIError(f"{method}: [{code}] {error.get('error_msg')}")

        time.sleep(REQUEST_DELAY)
        return payload["response"]

    raise VKAPIError(f"{method}: превышено число попыток из-за rate limit")


def resolve_owner_id(domain: str) -> int:
    groups = _call("groups.getById", {"group_id": domain})
    group = groups["groups"][0] if isinstance(groups, dict) else groups[0]
    return -group["id"]


def fetch_wall_batch(owner_id: int, offset: int, count: int = 100) -> dict:
    return _call(
        "wall.get",
        {
            "owner_id": owner_id,
            "offset": offset,
            "count": count,
            "filter": "owner",
        },
    )
