from __future__ import annotations

from typing import Any

import requests

from common import (
    get_settings,
    iso_from_retailcrm,
    retailcrm_get,
    supabase_headers,
    supabase_rest_url,
    utc_now_iso,
)


def fetch_all_orders() -> list[dict[str, Any]]:
    all_orders: list[dict[str, Any]] = []
    page = 1
    total_pages = 1

    while page <= total_pages:
        payload = retailcrm_get("/api/v5/orders", {"limit": 100, "page": page})
        all_orders.extend(payload["orders"])
        total_pages = payload["pagination"]["totalPageCount"]
        page += 1

    return all_orders


def parse_utm_source(order: dict[str, Any]) -> str | None:
    comment = order.get("customerComment") or ""
    if "utm_source=" in comment:
        return comment.split("utm_source=", 1)[1].strip()
    return None


def transform_order(order: dict[str, Any]) -> dict[str, Any]:
    items = order.get("items") or []
    address = ((order.get("delivery") or {}).get("address") or {})
    name = " ".join(part for part in [order.get("firstName"), order.get("lastName")] if part).strip()
    return {
        "retailcrm_order_id": order["id"],
        "order_number": order.get("number"),
        "customer_name": name or None,
        "phone": order.get("phone"),
        "email": order.get("email"),
        "status": order.get("status"),
        "order_method": order.get("orderMethod"),
        "order_type": order.get("orderType"),
        "site": order.get("site"),
        "city": address.get("city"),
        "address": address.get("text"),
        "utm_source": parse_utm_source(order),
        "items_count": sum(int(item.get("quantity", 0)) for item in items),
        "total_summ": order.get("totalSumm") or order.get("summ") or 0,
        "created_at": iso_from_retailcrm(order.get("createdAt")),
        "updated_at": iso_from_retailcrm(order.get("statusUpdatedAt")) or utc_now_iso(),
        "raw": order,
    }


def upsert_orders(rows: list[dict[str, Any]]) -> None:
    response = requests.post(
        supabase_rest_url("orders", "?on_conflict=retailcrm_order_id"),
        headers=supabase_headers(prefer="resolution=merge-duplicates,return=minimal"),
        json=rows,
        timeout=40,
    )
    response.raise_for_status()


def get_orders_for_alerts() -> list[dict[str, Any]]:
    response = requests.get(
        supabase_rest_url(
            "orders",
            "?select=id,retailcrm_order_id,order_number,total_summ,customer_name,telegram_alert_sent"
            "&total_summ=gt.50000&telegram_alert_sent=is.false&order=total_summ.desc",
        ),
        headers=supabase_headers(),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def send_telegram_alert(order: dict[str, Any]) -> None:
    settings = get_settings()
    text = (
        "New order above 50,000 KZT\n"
        f"Order: {order['order_number']}\n"
        f"Customer: {order.get('customer_name') or 'No name'}\n"
        f"Amount: {order['total_summ']}\n"
        f"RetailCRM ID: {order['retailcrm_order_id']}"
    )
    response = requests.post(
        f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
        json={"chat_id": settings.telegram_chat_id, "text": text},
        timeout=20,
    )
    if response.status_code >= 400:
        raise RuntimeError(response.text)


def mark_alert_sent(retailcrm_order_id: int) -> None:
    response = requests.patch(
        supabase_rest_url("orders", f"?retailcrm_order_id=eq.{retailcrm_order_id}"),
        headers=supabase_headers(prefer="return=minimal"),
        json={"telegram_alert_sent": True, "telegram_alert_sent_at": utc_now_iso()},
        timeout=20,
    )
    response.raise_for_status()


if __name__ == "__main__":
    retailcrm_orders = fetch_all_orders()
    rows = [transform_order(order) for order in retailcrm_orders]
    upsert_orders(rows)
    print(f"Synced {len(rows)} orders to Supabase.")

    alerts = get_orders_for_alerts()
    for order in alerts:
        try:
            send_telegram_alert(order)
            mark_alert_sent(order["retailcrm_order_id"])
            print(f"Telegram alert sent for order {order['order_number']}")
        except Exception as exc:
            print(
                "Telegram alert failed. Open the bot in Telegram, press /start, "
                f"and rerun the sync script. Order: {order['order_number']}. Error: {exc}"
            )
            break

    if not alerts:
        print("No new high-value orders for Telegram alerts.")
