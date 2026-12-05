"""投放指标计算的行为契约。

这些指标是给客户看的商业数字，必须由代码算准，且任何异常输入都不能让页面崩掉。
"""

import pytest

from app.domain.metrics import compute

RAW = {
    "impressions": 10000,
    "clicks": 250,
    "leads": 40,
    "spend": 2000,
    "revenue": 8000,
    "customers": 8,
}


def test_basic_metrics():
    m = compute(RAW)
    assert m.impressions == 10000
    assert m.clicks == 250
    assert m.leads == 40
    assert m.spend == 2000
    assert m.ctr == pytest.approx(0.025)
    assert m.lead_rate == pytest.approx(0.16)
    assert m.cpl == pytest.approx(50.0)
    assert m.cac == pytest.approx(250.0)
    assert m.roas == pytest.approx(4.0)


def test_ratios_are_proportions_not_percentages():
    assert compute(RAW).ctr < 1


def test_zero_impressions_does_not_crash():
    assert compute({**RAW, "impressions": 0}).ctr == 0.0


def test_zero_clicks_does_not_crash():
    assert compute({**RAW, "clicks": 0}).lead_rate == 0.0


def test_zero_leads_does_not_crash():
    assert compute({**RAW, "leads": 0}).cpl == 0.0


def test_zero_spend_does_not_crash():
    assert compute({**RAW, "spend": 0}).roas == 0.0


def test_zero_customers_does_not_crash():
    assert compute({**RAW, "customers": 0}).cac == 0.0


def test_empty_raw_returns_all_zeros():
    m = compute({})
    assert m.impressions == 0
    assert m.ctr == 0.0
    assert m.roas == 0.0


def test_missing_keys_default_to_zero():
    m = compute({"impressions": 1000, "clicks": 100})
    assert m.leads == 0
    assert m.spend == 0.0


def test_metrics_are_deterministic():
    assert compute(RAW) == compute(RAW)


def test_ratios_are_rounded_to_a_stable_precision():
    m = compute({"impressions": 3, "clicks": 1})
    assert m.ctr == round(1 / 3, 4)
