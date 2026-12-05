"""报价计算的行为契约。

金额必须精确。这里锁定的是「浮点不能渗进金额」这条底线 ——
一旦让 0.1 * 3 变成 0.30000000000000004，客户就会看到莫名其妙的金额。
"""

import pytest

from app.domain.pricing import QuoteItem, quote


def test_line_amount_is_quantity_times_unit_price():
    p = quote([QuoteItem("英文落地页", 1, 1200.0)])
    assert p.lines[0].amount == 1200.0


def test_subtotal_sums_all_lines():
    p = quote([QuoteItem("落地页", 1, 1200.0), QuoteItem("内容日历", 1, 800.0)])
    assert p.subtotal == 2000.0


def test_float_multiplication_does_not_leak_into_money():
    p = quote([QuoteItem("按次计费", 3, 0.1)])
    assert p.lines[0].amount == 0.3


def test_money_rounds_half_up():
    # round(0.125, 2) 在 Python 里是 0.12（银行家舍入），业务上必须是 0.13
    p = quote([QuoteItem("测试项", 1, 0.125)])
    assert p.lines[0].amount == 0.13


def test_discount_reduces_total():
    p = quote([QuoteItem("打包方案", 1, 1000.0)], discount_rate=0.1)
    assert p.discount == 100.0
    assert p.total == 900.0


def test_total_always_equals_subtotal_minus_discount():
    p = quote([QuoteItem("A", 2, 500.0), QuoteItem("B", 1, 300.0)], discount_rate=0.15)
    assert p.total == pytest.approx(p.subtotal - p.discount)


def test_zero_discount_by_default():
    p = quote([QuoteItem("A", 1, 500.0)])
    assert p.discount == 0.0
    assert p.total == 500.0


def test_discount_cannot_exceed_subtotal():
    p = quote([QuoteItem("A", 1, 100.0)], discount_rate=1.5)
    assert p.total >= 0.0
    assert p.discount <= p.subtotal


def test_negative_discount_is_clamped_to_zero():
    p = quote([QuoteItem("A", 1, 100.0)], discount_rate=-0.5)
    assert p.discount == 0.0


def test_empty_quote_is_all_zero():
    p = quote([])
    assert p.subtotal == 0.0
    assert p.total == 0.0
    assert p.lines == []


def test_currency_is_configurable():
    assert quote([QuoteItem("A", 1, 100.0)], currency="CNY").currency == "CNY"
    assert quote([QuoteItem("A", 1, 100.0)]).currency == "USD"


def test_quote_is_deterministic():
    items = [QuoteItem("A", 3, 333.33)]
    assert quote(items, discount_rate=0.07) == quote(items, discount_rate=0.07)
