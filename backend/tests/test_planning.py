"""模板选择的行为契约。

核心原则：该用哪套话术由状态机决定，不由模型自由发挥。
模型只负责把模板里的占位符填成贴合客户的具体文字。
"""

from app.domain.metrics import compute
from app.domain.planning import choose_outreach_playbook, choose_review_playbook
from app.schemas.client import IcpBreakdown

THRESHOLDS = {
    "cpl_warn": 80.0,
    "ctr_warn": 0.015,
    "lead_rate_warn": 0.03,
    "roas_healthy": 2.5,
}


def bd(o, p, g, b):
    return IcpBreakdown(overseas_maturity=o, product_maturity=p, marketing_gap=g, buying_power=b)


def test_c_grade_is_nurtured_not_pitched():
    assert choose_outreach_playbook("C", bd(20, 25, 85, 20)) == "nurture"


def test_big_budget_with_small_gap_uses_supplement_angle():
    assert choose_outreach_playbook("A", bd(85, 80, 70, 90)) == "budget_first"


def test_mature_product_with_overseas_presence_uses_proof_angle():
    assert choose_outreach_playbook("B", bd(80, 80, 85, 70)) == "proof_first"


def test_default_is_gap_angle():
    assert choose_outreach_playbook("B", bd(65, 72, 90, 80)) == "gap_first"


def test_choice_is_deterministic():
    args = ("B", bd(65, 72, 90, 80))
    assert choose_outreach_playbook(*args) == choose_outreach_playbook(*args)


def test_high_cpl_points_to_landing_page_not_traffic():
    m = compute({"impressions": 48000, "clicks": 1150, "leads": 34, "spend": 3000, "revenue": 9000, "customers": 2})
    assert m.cpl > THRESHOLDS["cpl_warn"]
    assert choose_review_playbook(m, THRESHOLDS) == "high_cpl"


def test_low_ctr_is_flagged_when_cpl_is_fine():
    m = compute({"impressions": 100000, "clicks": 500, "leads": 40, "spend": 1000, "revenue": 5000, "customers": 2})
    assert m.ctr < THRESHOLDS["ctr_warn"]
    assert m.cpl < THRESHOLDS["cpl_warn"]
    assert choose_review_playbook(m, THRESHOLDS) == "low_ctr"


def test_weak_lead_rate_is_flagged_when_other_metrics_are_fine():
    m = compute({"impressions": 10000, "clicks": 500, "leads": 5, "spend": 300, "revenue": 3000, "customers": 1})
    assert m.cpl < THRESHOLDS["cpl_warn"]
    assert m.ctr > THRESHOLDS["ctr_warn"]
    assert m.lead_rate < THRESHOLDS["lead_rate_warn"]
    assert choose_review_playbook(m, THRESHOLDS) == "weak_lead_rate"


def test_healthy_metrics_recommend_scaling():
    m = compute({"impressions": 10000, "clicks": 300, "leads": 40, "spend": 1000, "revenue": 6000, "customers": 4})
    assert m.roas >= THRESHOLDS["roas_healthy"]
    assert choose_review_playbook(m, THRESHOLDS) == "healthy"


def test_cpl_is_checked_before_other_problems():
    m = compute({"impressions": 100000, "clicks": 200, "leads": 2, "spend": 5000, "revenue": 100, "customers": 0})
    assert choose_review_playbook(m, THRESHOLDS) == "high_cpl"


def test_review_choice_is_deterministic():
    m = compute({"impressions": 10000, "clicks": 300, "leads": 40, "spend": 1000, "revenue": 6000, "customers": 4})
    assert choose_review_playbook(m, THRESHOLDS) == choose_review_playbook(m, THRESHOLDS)
