"""Generic client for other external data APIs (partner APIs, ...). Owned by Workstream A.
Eevo has its own client in core/eevo.py.

Each API is a named "source" configured in .env:
    PARTNER_API_BASE_URL=https://...
    PARTNER_API_KEY=...
Then:  data_api.get("partner", "/some/endpoint", params={...})
       data_api.post("partner", "/some/endpoint", json={...})
If an API needs anything more unusual, give it its own module in core/sources/.
"""
import httpx

from core import config


def _request(method: str, source: str, path: str, **kwargs) -> dict | list:
    s = config.source_settings(source)
    if not s["base_url"]:
        raise RuntimeError(f"{source.upper()}_API_BASE_URL is not set in .env")
    headers = kwargs.pop("headers", {})
    if s["api_key"]:
        headers[s["auth_header"]] = f"{s['auth_prefix']}{s['api_key']}"
    resp = httpx.request(
        method,
        f"{s['base_url'].rstrip('/')}/{path.lstrip('/')}",
        headers=headers,
        timeout=kwargs.pop("timeout", 30),
        **kwargs,
    )
    resp.raise_for_status()
    return resp.json()


def get(source: str, path: str, params: dict | None = None, **kwargs) -> dict | list:
    return _request("GET", source, path, params=params, **kwargs)


def post(source: str, path: str, json: dict | None = None, **kwargs) -> dict | list:
    return _request("POST", source, path, json=json, **kwargs)
