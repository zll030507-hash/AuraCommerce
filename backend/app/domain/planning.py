"""模板选择 —— 纯函数。

**该用哪套话术由状态机决定，不由模型自由发挥。**
模型只负责把模板里的占位符填成贴合客户的具体文字。

所有阈值都用分数判断，而不是匹配信号 code —— 信号 code 会随数据源变化，
而分数是稳定的抽象。
"""

from app.schemas.client import CampaignMetrics, IcpBreakdown


def choose_outreach_playbook(grade: str, breakdown: IcpBreakdown) -> str:
    """决定首触用哪套角度。"""
    # 太早期或没有出海意图的客户，推销只会损害品牌
    if grade == "C":
        return "nurture"

    # 有钱但缺口相对小 —— 通常意味着已有内部市场团队。
    # 任何听起来像「替代他们」的话术都会触发防御，所以定位为补位。
    if breakdown.buying_power >= 80 and breakdown.marketing_gap <= 70:
        return "budget_first"

    # 产品与出海都成熟，缺的是可信度 —— 用交付结果说话
    if breakdown.product_maturity >= 75 and breakdown.overseas_maturity >= 75:
        return "proof_first"

    # 默认：缺口最突出，用同行差距切入
    return "gap_first"


def choose_review_playbook(
    metrics: CampaignMetrics,
    thresholds: dict[str, float],
) -> str:
    """决定复盘用哪套诊断框架。

    顺序很重要：CPL 是最贵的问题，必须最先被诊断。
    """
    if metrics.cpl > thresholds["cpl_warn"]:
        return "high_cpl"
    if metrics.ctr < thresholds["ctr_warn"]:
        return "low_ctr"
    if metrics.lead_rate < thresholds["lead_rate_warn"]:
        return "weak_lead_rate"
    if metrics.roas >= thresholds["roas_healthy"]:
        return "healthy"
    return "high_cpl"
