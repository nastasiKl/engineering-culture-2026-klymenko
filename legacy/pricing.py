"""Розрахунок вартості замовлення.

Модуль розбито на окремі кроки розрахунку з іменованими константами,
зберігаючи незмінну поведінку початкової реалізації.
"""

from collections.abc import Iterable
from typing import Any, NamedTuple


class DiscountRates(NamedTuple):
    high_rate: float
    mid_rate: float


BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MID_ORDER_THRESHOLD = 500
CUSTOMER_DISCOUNTS: dict[str, DiscountRates] = {
    "regular": DiscountRates(high_rate=0.1, mid_rate=0.05),
    "vip": DiscountRates(high_rate=0.15, mid_rate=0.1),
    "staff": DiscountRates(high_rate=0.2, mid_rate=0.15),
}

WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
LOCAL_DELIVERY_COST = 0
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_DISCOUNTED_DELIVERY_COST = 100
INTERNATIONAL_BASE_DELIVERY_COST = 150
FREE_DELIVERY_COST = 0


def _calculate_subtotal(items: Iterable[dict[str, Any]]) -> float:
    subtotal = 0.0
    for item in items:
        quantity = item["quantity"]
        price = item["price"]
        if quantity <= 0 or price <= 0:
            continue

        line = price * quantity
        if quantity >= BULK_QUANTITY_THRESHOLD:
            line -= line * BULK_DISCOUNT_RATE
        subtotal += line
    return subtotal


def _apply_customer_discount(total: float, customer_type: str) -> float:
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total

    if total > HIGH_ORDER_THRESHOLD:
        return total - total * rates.high_rate
    if total > MID_ORDER_THRESHOLD:
        return total - total * rates.mid_rate
    return total


def _apply_promo_code(total: float, promo_code: str | None) -> float:
    if promo_code == WELCOME_PROMO_CODE:
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _calculate_delivery(total: float, region: str) -> float:
    if region == "local":
        return LOCAL_DELIVERY_COST
    if region == "national":
        return FREE_DELIVERY_COST if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_COST

    # Усі регіони, крім local і national, рахуються як міжнародні (поведінка оригіналу).
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_DISCOUNTED_DELIVERY_COST
    return INTERNATIONAL_BASE_DELIVERY_COST


def calculate_order_total(
    items: Iterable[dict[str, Any]],
    customer_type: str,
    promo_code: str | None,
    region: str,
) -> float:
    """Calculate the order total using bulk, customer, promo, then delivery rules.

    The returned total is rounded to two decimal places and never below zero.
    """
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
