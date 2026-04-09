from __future__ import annotations

import json

from common import get_settings, load_mock_orders, retailcrm_get, retailcrm_post


def transform_order(source_order: dict, index: int) -> dict:
    utm_source = source_order.get("customFields", {}).get("utm_source")
    return {
        "externalId": f"mock-{index + 1:03d}",
        "firstName": source_order["firstName"],
        "lastName": source_order["lastName"],
        "phone": source_order["phone"],
        "email": source_order["email"],
        "orderType": "main",
        "orderMethod": source_order.get("orderMethod", "shopping-cart"),
        "status": source_order.get("status", "new"),
        "customerComment": f"utm_source={utm_source}" if utm_source else None,
        "items": source_order["items"],
        "delivery": source_order.get("delivery"),
    }


def ensure_reference_data() -> None:
    refs = {
        "sites": retailcrm_get("/api/v5/reference/sites"),
        "orderTypes": retailcrm_get("/api/v5/reference/order-types"),
        "orderMethods": retailcrm_get("/api/v5/reference/order-methods"),
        "statuses": retailcrm_get("/api/v5/reference/statuses"),
    }
    if "main" not in refs["orderTypes"]["orderTypes"]:
        raise RuntimeError("RetailCRM order type 'main' not found")


if __name__ == "__main__":
    settings = get_settings()
    ensure_reference_data()
    orders = load_mock_orders()

    created = 0
    skipped = 0
    errors = 0

    for index, source_order in enumerate(orders):
        payload = {
            "site": settings.retailcrm_site_code,
            "order": json.dumps(transform_order(source_order, index), ensure_ascii=False),
        }
        try:
            result = retailcrm_post("/api/v5/orders/create", payload)
            created += 1
            print(f"Created order #{result['id']} from mock-{index + 1:03d}")
        except Exception as exc:
            message = str(exc)
            if "externalId" in message and "already exists" in message:
                skipped += 1
                print(f"Skipped existing mock-{index + 1:03d}")
            else:
                errors += 1
                print(f"Failed mock-{index + 1:03d}: {exc}")

    print(f"Done. Created={created}, Skipped={skipped}, Errors={errors}")
