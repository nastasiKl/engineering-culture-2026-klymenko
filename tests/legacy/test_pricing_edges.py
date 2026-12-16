"""Граничні сценарії публічного контракту розрахунку ціни."""

import pytest

from legacy.pricing import calculate_order_total


def test_empty_order_adds_only_international_delivery():
    assert calculate_order_total([], "regular", None, "international") == 150.0


def test_zero_quantity_item_contributes_nothing():
    items = [{"price": 100, "quantity": 0}]

    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_price_item_is_ignored():
    items = [{"price": -10, "quantity": 2}]

    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_single_item_with_quantity_one_has_no_bulk_discount():
    items = [{"price": 100, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [(9, 90.0), (10, 95.0)],
)
def test_bulk_discount_starts_at_ten_items(quantity, expected):
    items = [{"price": 10, "quantity": quantity}]

    assert calculate_order_total(items, "regular", None, "local") == expected


def test_regular_customer_gets_no_discount_at_exactly_500():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_customer_gets_mid_tier_discount_above_500():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 475.95


def test_unknown_customer_type_gets_no_customer_discount():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 600.0


def test_welcome_promo_applies_five_percent_discount():
    items = [{"price": 100, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 95.0


def test_spring_promo_applies_only_above_300():
    items = [{"price": 300, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_national_delivery_is_not_free_at_exactly_800():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_national_delivery_is_free_above_800():
    items = [{"price": 801, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 801.0


def test_staff_customer_gets_twenty_percent_discount_above_1000():
    items = [{"price": 1100, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 880.0


def test_spring_promo_subtracts_fifty_when_eligible():
    items = [{"price": 400, "quantity": 1}]

    assert calculate_order_total(items, "guest", "SPRING", "local") == 350.0
