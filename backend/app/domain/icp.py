"""ICP 评分 —— 纯函数，不依赖任何外部 IO。

三条性质是刻意设计的（照搬旧项目 BANT 计分的做法，因为正是这三条让它可测、可回放、可解释）：

1. **与信号顺序无关**：先执行全部 floor、再执行全部 cap，同一个信号集合永远算出同一分数。
2. **负面信号优先**：cap 在 floor 之后执行，压得住漂亮的正面措辞。
3. **基础分不为零**：新客户也有基础分，否则雷达图全零，看不出相对差异。

分数不落盘，每次都由原始信号现算 —— 改动权重后所有客户自动按新口径重评。
"""

from collections.abc import Iterable
from typing import Literal

from app.schemas.client import (
    DIMENSION_LABELS,
    Icp,
    IcpBreakdown,
    IcpDimension,
    IcpSignal,
)

D = IcpDimension

BASE: dict[IcpDimension, int] = {
    D.overseas_maturity: 35,
    D.product_maturity: 40,
    D.marketing_gap: 40,
    D.buying_power: 30,
}

# 权重之和必须为 1.0，由单测锁定。
# 「营销缺口」权重最高，因为这个产品的生意本质就是缺口越大、越需要服务。
WEIGHTS: dict[IcpDimension, float] = {
    D.marketing_gap: 0.35,
    D.overseas_maturity: 0.25,
    D.product_maturity: 0.20,
    D.buying_power: 0.20,
}

GRADE_A_THRESHOLD = 80
GRADE_B_THRESHOLD = 60


def score_breakdown(signals: Iterable[IcpSignal]) -> IcpBreakdown:
    """把信号集合换算成四维分数。"""
    signals = list(signals)
    scores = dict(BASE)

    for signal in signals:
        if signal.mode == "floor":
            scores[signal.dimension] = max(scores[signal.dimension], signal.target)

    for signal in signals:
        if signal.mode == "cap":
            scores[signal.dimension] = min(scores[signal.dimension], signal.target)

    return IcpBreakdown(
        overseas_maturity=scores[D.overseas_maturity],
        product_maturity=scores[D.product_maturity],
        marketing_gap=scores[D.marketing_gap],
        buying_power=scores[D.buying_power],
    )


def composite(breakdown: IcpBreakdown) -> int:
    """加权求和。

    刻意使用 `int(x + 0.5)` 而不是 `round()`：Python 的 round 是银行家舍入，
    round(0.5) == 0，而业务语义要求四舍五入。旧项目前后端各写一份计分逻辑时，
    正是栽在这个差异上。
    """
    raw = sum(WEIGHTS[dim] * getattr(breakdown, dim.value) for dim in IcpDimension)
    return max(0, min(100, int(raw + 0.5)))


def grade_of(score: int) -> Literal["A", "B", "C"]:
    if score >= GRADE_A_THRESHOLD:
        return "A"
    if score >= GRADE_B_THRESHOLD:
        return "B"
    return "C"


def evaluate(signals: Iterable[IcpSignal]) -> Icp:
    signals = list(signals)
    breakdown = score_breakdown(signals)
    score = composite(breakdown)
    grade = grade_of(score)
    return Icp(
        score=score,
        grade=grade,
        breakdown=breakdown,
        signals=signals,
        verdict=_verdict(score, grade, breakdown),
        reasons=_reasons(signals),
    )


_GRADE_LEAD = {
    "A": "优先跟进",
    "B": "次优先，可走批量触达",
    "C": "暂不投入，留在观察池",
}


def _verdict(score: int, grade: Literal["A", "B", "C"], breakdown: IcpBreakdown) -> str:
    dominant = max(IcpDimension, key=lambda dim: getattr(breakdown, dim.value))
    return (
        f"{_GRADE_LEAD[grade]}：{DIMENSION_LABELS[dominant]}是最强信号，"
        f"综合分 {score}（{grade} 级）"
    )


def _reasons(signals: list[IcpSignal]) -> list[str]:
    """每一条理由都必须能追溯到一个具体信号及其证据，不写空泛形容词。"""
    if not signals:
        return ["暂无有效信号，按基础分评估"]

    reasons = []
    for signal in signals:
        direction = "压低" if signal.mode == "cap" else "抬升"
        reasons.append(
            f"[{signal.code}] {DIMENSION_LABELS[signal.dimension]}被{direction}至 "
            f"{signal.target} 分 —— {signal.label}（依据：{signal.evidence}）"
        )
    return reasons
