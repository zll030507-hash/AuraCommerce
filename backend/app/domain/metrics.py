"""投放指标计算 —— 纯函数。

这是整个项目里最不能被模型碰的部分。ROAS 算错、CAC 算错，客户一眼就能看出来，
而且错得毫无价值。所以指标一律由这里计算，模型只负责解读数字。

约定：
- 比率类指标（ctr / lead_rate）返回**比例**而非百分数，格式化成 % 由前端负责；
- 分母为 0 时一律返回 0.0，不抛异常 —— 演示时少一天数据也不该让整页崩掉；
- 固定保留 4 位小数，避免前端显示时浮点尾数抖动。
"""

from app.schemas.client import CampaignMetrics

PRECISION = 4


def _num(raw: dict[str, float], key: str) -> float:
    return float(raw.get(key, 0) or 0)


def _ratio(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return round(numerator / denominator, PRECISION)


def compute(raw: dict[str, float]) -> CampaignMetrics:
    impressions = _num(raw, "impressions")
    clicks = _num(raw, "clicks")
    leads = _num(raw, "leads")
    spend = _num(raw, "spend")
    revenue = _num(raw, "revenue")
    customers = _num(raw, "customers")

    return CampaignMetrics(
        impressions=int(impressions),
        clicks=int(clicks),
        leads=int(leads),
        spend=spend,
        ctr=_ratio(clicks, impressions),
        lead_rate=_ratio(leads, clicks),
        cpl=_ratio(spend, leads),
        cac=_ratio(spend, customers),
        roas=_ratio(revenue, spend),
    )
