"""ICP 评分的行为契约。

这些测试锁定的是「性质」而不是「数字」：顺序无关、幂等、负面信号优先、
基础分不为零、舍入方式明确。以后调整权重的数值不会让这些测试失效，
但一旦破坏这些性质，测试立刻报警。
"""

import pytest

from app.domain.icp import BASE, WEIGHTS, composite, evaluate, grade_of, score_breakdown
from app.schemas.client import IcpBreakdown, IcpDimension, IcpSignal

D = IcpDimension


def sig(dimension, target, mode="floor", code="x"):
    return IcpSignal(
        code=code,
        dimension=dimension,
        label=code,
        evidence="测试",
        mode=mode,
        target=target,
    )


def test_empty_signals_falls_back_to_base_scores():
    bd = score_breakdown([])
    assert bd.overseas_maturity == BASE[D.overseas_maturity]
    assert bd.product_maturity == BASE[D.product_maturity]
    assert bd.marketing_gap == BASE[D.marketing_gap]
    assert bd.buying_power == BASE[D.buying_power]


def test_base_scores_are_not_zero():
    assert all(v > 0 for v in BASE.values())


def test_floor_raises_dimension_to_target():
    bd = score_breakdown([sig(D.marketing_gap, 88)])
    assert bd.marketing_gap == 88


def test_floor_never_lowers_existing_value():
    bd = score_breakdown([sig(D.marketing_gap, 10)])
    assert bd.marketing_gap == max(BASE[D.marketing_gap], 10)


def test_cap_lowers_dimension_to_target():
    bd = score_breakdown([sig(D.buying_power, 20, mode="cap")])
    assert bd.buying_power == 20


def test_cap_wins_over_floor():
    # 负面信号必须压得住正面措辞，否则分数会被漂亮话骗上去
    bd = score_breakdown([sig(D.buying_power, 90), sig(D.buying_power, 30, mode="cap", code="y")])
    assert bd.buying_power == 30


def test_result_is_order_independent():
    signals = [
        sig(D.marketing_gap, 88),
        sig(D.marketing_gap, 70),
        sig(D.buying_power, 30, mode="cap"),
        sig(D.buying_power, 80),
        sig(D.overseas_maturity, 65),
    ]
    assert score_breakdown(signals) == score_breakdown(list(reversed(signals)))


def test_scoring_is_idempotent():
    signals = [sig(D.marketing_gap, 88), sig(D.buying_power, 30, mode="cap")]
    assert score_breakdown(signals) == score_breakdown(signals)


def test_breakdown_stays_within_bounds():
    bd = score_breakdown([sig(D.marketing_gap, 100), sig(D.buying_power, 0, mode="cap")])
    for value in bd.model_dump().values():
        assert 0 <= value <= 100


def test_composite_weights_sum_to_one():
    assert pytest.approx(sum(WEIGHTS.values()), abs=1e-9) == 1.0


def test_composite_uses_round_half_up_not_bankers_rounding():
    # round(0.5) 在 Python 里是 0；业务上必须得 1
    bd = IcpBreakdown(overseas_maturity=2, product_maturity=0, marketing_gap=0, buying_power=0)
    assert composite(bd) == 1


def test_grade_boundaries():
    assert grade_of(100) == "A"
    assert grade_of(80) == "A"
    assert grade_of(79) == "B"
    assert grade_of(60) == "B"
    assert grade_of(59) == "C"
    assert grade_of(0) == "C"


def test_evaluate_returns_explainable_result():
    result = evaluate(
        [sig(D.marketing_gap, 88, code="no_english_site"), sig(D.buying_power, 80, code="series_a")]
    )
    assert result.score == composite(result.breakdown)
    assert result.grade == grade_of(result.score)
    assert result.verdict
    assert result.reasons
    assert any("no_english_site" in reason for reason in result.reasons)


def test_strong_signals_outrank_weak_ones():
    strong = evaluate([sig(D.marketing_gap, 90), sig(D.buying_power, 85)])
    weak = evaluate([sig(D.marketing_gap, 30, mode="cap"), sig(D.buying_power, 20, mode="cap")])
    assert strong.score > weak.score
