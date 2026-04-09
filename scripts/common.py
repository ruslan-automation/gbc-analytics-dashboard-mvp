from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env.local"
MOCK_ORDERS_PATH = ROOT / "mock_orders.json"


def load_env_file(path: Path = ENV_PATH) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass
class Settings:
    retailcrm_base_url: str
    retailcrm_api_key: str
    retailcrm_site_code: str
    supabase_url: str
    supabase_publishable_key: str
    supabase_secret_key: str
    supabase_personal_access_token: str | None
    supabase_project_ref: str | None
    telegram_bot_token: str
    telegram_chat_id: str


def get_settings() -> Settings:
    load_env_file()
    return Settings(
        retailcrm_base_url=os.environ["RETAILCRM_BASE_URL"].rstrip("/"),
        retailcrm_api_key=os.environ["RETAILCRM_API_KEY"],
        retailcrm_site_code=os.environ.get("RETAILCRM_SITE_CODE", "rus-lan-1993"),
        supabase_url=os.environ["SUPABASE_URL"].rstrip("/"),
        supabase_publishable_key=os.environ["SUPABASE_PUBLISHABLE_KEY"],
        supabase_secret_key=os.environ["SUPABASE_SECRET_KEY"],
        supabase_personal_access_token=os.environ.get("SUPABASE_PERSONAL_ACCESS_TOKEN"),
        supabase_project_ref=os.environ.get("SUPABASE_PROJECT_REF"),
        telegram_bot_token=os.environ["TELEGRAM_BOT_TOKEN"],
        telegram_chat_id=str(os.environ["TELEGRAM_CHAT_ID"]),
    )


def retailcrm_get(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    settings = get_settings()
    response = requests.get(
        f"{settings.retailcrm_base_url}{path}",
        headers={"X-API-KEY": settings.retailcrm_api_key, "Accept": "application/json"},
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("success", False):
        raise RuntimeError(payload)
    return payload


def retailcrm_post(path: str, data: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    response = requests.post(
        f"{settings.retailcrm_base_url}{path}",
        headers={"X-API-KEY": settings.retailcrm_api_key},
        data=data,
        timeout=30,
    )
    payload = response.json()
    if response.status_code >= 400 or not payload.get("success", False):
        raise RuntimeError(payload)
    return payload


def supabase_rest_url(table: str, query: str = "") -> str:
    settings = get_settings()
    return f"{settings.supabase_url}/rest/v1/{table}{query}"


def supabase_headers(use_secret: bool = True, prefer: str | None = None) -> dict[str, str]:
    settings = get_settings()
    key = settings.supabase_secret_key if use_secret else settings.supabase_publishable_key
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer
    return headers


def supabase_execute_sql(query: str) -> Any:
    settings = get_settings()
    if not settings.supabase_personal_access_token or not settings.supabase_project_ref:
        raise RuntimeError("SUPABASE_PERSONAL_ACCESS_TOKEN and SUPABASE_PROJECT_REF are required")

    response = requests.post(
        f"https://api.supabase.com/v1/projects/{settings.supabase_project_ref}/database/query",
        headers={
            "Authorization": f"Bearer {settings.supabase_personal_access_token}",
            "Content-Type": "application/json",
        },
        json={"query": query},
        timeout=40,
    )
    response.raise_for_status()
    return response.json()


def load_mock_orders() -> list[dict[str, Any]]:
    return json.loads(MOCK_ORDERS_PATH.read_text(encoding="utf-8"))


def iso_from_retailcrm(value: str | None) -> str | None:
    if not value:
        return None
    dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.isoformat()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
