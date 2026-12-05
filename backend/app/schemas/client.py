"""客户档案的唯一数据契约。

设计原则（贯穿全项目）：
1. 数据文件只保存「原始观察」——信号（signals）、投放原始数（raw），
   所有分数与指标一律由 domain/ 下的纯函数计算，不落盘。
2. 每个环节的产出都必须自带「为什么」——reasons / hook / basis_note，
   让演示者能解释 AI 的判断依据，而不是给一个黑盒结论。
3. 环节之间通过同一个 Client 对象传递，前一环节的输出就是后一环节的输入。
"""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Stage(str, Enum):
    """客户旅程阶段，与 5 个业务环节一一对应。"""

    discovered = "discovered"  # 已发掘，尚未分析
    analyzed = "analyzed"  # 环节 1 完成
    contacted = "contacted"  # 环节 2 完成
    proposed = "proposed"  # 环节 3 完成
    delivered = "delivered"  # 环节 4 完成
    reviewed = "reviewed"  # 环节 5 完成


STAGE_ORDER: list[Stage] = [
    Stage.discovered,
    Stage.analyzed,
    Stage.contacted,
    Stage.proposed,
    Stage.delivered,
    Stage.reviewed,
]

STAGE_LABELS: dict[Stage, str] = {
    Stage.discovered: "已发掘",
    Stage.analyzed: "已分析",
    Stage.contacted: "已触达",
    Stage.proposed: "已出方案",
    Stage.delivered: "已交付",
    Stage.reviewed: "已复盘",
}


class IcpDimension(str, Enum):
    overseas_maturity = "overseas_maturity"
    product_maturity = "product_maturity"
    marketing_gap = "marketing_gap"
    buying_power = "buying_power"


DIMENSION_LABELS: dict[IcpDimension, str] = {
    IcpDimension.overseas_maturity: "出海成熟度",
    IcpDimension.product_maturity: "AI 产品力",
    IcpDimension.marketing_gap: "营销缺口",
    IcpDimension.buying_power: "付费能力",
}


class IcpSignal(BaseModel):
    """一条 ICP 信号。

    `mode` + `target` 共同构成幂等计分规则，完全照搬自旧项目的 FLOORS/CAPS 思路：
    - floor：把该维度提升到不低于 target
    - cap：把该维度压低到不高于 target

    因为只有「抬到下限」和「压到上限」两种操作，同一个信号集合无论顺序如何，
    算出的分数永远相同 —— 可重放、可单测、可解释。
    """

    code: str = Field(description="信号码，如 no_english_site")
    dimension: IcpDimension
    label: str = Field(description="人话描述，如「官网没有英文版」")
    evidence: str = Field(description="证据来源，如 nevamind.ai 首页仅中文")
    mode: Literal["floor", "cap"] = "floor"
    target: int = Field(ge=0, le=100, description="该维度被抬到/压到的分值")


class IcpBreakdown(BaseModel):
    overseas_maturity: int
    product_maturity: int
    marketing_gap: int
    buying_power: int


class Icp(BaseModel):
    """ICP 评估结果 —— 全部由 domain/icp.py 计算得出，不存进 JSON。"""

    score: int = Field(ge=0, le=100, description="四维加权后的综合分")
    grade: Literal["A", "B", "C"]
    breakdown: IcpBreakdown
    signals: list[IcpSignal]
    verdict: str = Field(description="一句话结论，如「缺口明确、预算充足，优先跟进」")
    reasons: list[str] = Field(description="可解释的筛选理由")


class OutreachMessage(BaseModel):
    channel: Literal["email", "linkedin", "wechat"]
    subject: str | None = None
    body: str
    hook: str = Field(description="这条话术引用了客户的哪条具体信息，用于证明个性化不是空话")


class FollowUpStep(BaseModel):
    day: int
    channel: str
    body: str
    goal: str = Field(description="这一步想达成什么，如「确认是否已看到首封邮件」")


class Outreach(BaseModel):
    primary: OutreachMessage = Field(description="完整版首触")
    short: OutreachMessage = Field(description="短版首触，用于 LinkedIn 私信等限制字数的渠道")
    followups: list[FollowUpStep]
    basis_note: str = Field(description="触达策略依据：为什么选这个渠道和这套节奏")


class ProposalModule(BaseModel):
    name: str
    pain: str = Field(description="这个模块解决客户的哪个具体痛点")
    scope: str
    duration_weeks: int


class PricingLine(BaseModel):
    label: str
    qty: float
    unit_price: float
    amount: float = Field(description="由 domain/pricing.py 计算，模型不参与")


class Pricing(BaseModel):
    lines: list[PricingLine]
    subtotal: float
    discount: float
    total: float
    currency: str = "USD"


class Proposal(BaseModel):
    title: str
    summary: str
    modules: list[ProposalModule]
    pricing: Pricing
    timeline_weeks: int


class DeliveryTask(BaseModel):
    id: str
    phase: str = Field(description="所属阶段，如「第 1 周：基础建设」")
    title: str
    owner: str
    deliverable: str
    acceptance: str = Field(description="验收标准，用于说明任务完成与否")
    due_day: int


class DeliverySample(BaseModel):
    """可点开查看的真实交付样例，比文字描述更有说服力。"""

    title: str
    kind: Literal["markdown", "html", "csv"]
    content: str


class Delivery(BaseModel):
    tasks: list[DeliveryTask]
    samples: list[DeliverySample]


class CampaignMetrics(BaseModel):
    """投放指标 —— 全部由 domain/metrics.py 计算，模型只负责解读。"""

    impressions: int
    clicks: int
    leads: int
    spend: float
    ctr: float
    cpl: float
    cac: float
    roas: float
    lead_rate: float


class Review(BaseModel):
    raw: dict[str, float] = Field(description="模拟投放原始数，来自数据文件")
    metrics: CampaignMetrics
    findings: list[str] = Field(description="诊断结论，按影响程度排序")
    next_actions: list[str] = Field(description="下一轮优化建议")


class Client(BaseModel):
    """贯穿 5 个环节的唯一载体。

    每个环节只往里追加自己的字段，前端整体替换整个对象而不做字段 diff ——
    这样省掉「哪些字段变了」这一整类 bug。
    """

    id: str
    company: str
    domain: str
    industry: str
    hq: str
    one_liner: str
    stage: Stage = Stage.discovered

    icp: Icp | None = None
    outreach: Outreach | None = None
    proposal: Proposal | None = None
    delivery: Delivery | None = None
    review: Review | None = None

    @property
    def sort_key(self) -> tuple[int, str]:
        """客户池排序用：ICP 分高者在前，未分析的排最后。"""
        return (self.icp.score if self.icp else -1, self.id)
