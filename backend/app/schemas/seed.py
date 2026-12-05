"""数据文件契约（seed）。

分工严格：
- `ClientSeed`  —— 落盘在 data/clients/*.json 的「原始观察」：信号、痛点、投放原始数
- `Client`      —— 运行时由 seed 计算/填充出的完整档案（见 schemas/client.py）

这样改评分规则时，所有客户自动按新口径重算，不会出现数据文件与代码口径打架。
"""

from pydantic import BaseModel, Field

from app.schemas.client import IcpSignal


class ClientSeed(BaseModel):
    id: str
    company: str
    domain: str
    industry: str
    hq: str
    one_liner: str

    signals: list[IcpSignal] = Field(
        default_factory=list,
        description="ICP 原始信号。分数由 domain/icp.py 换算，不在此处保存",
    )
    pains: list[str] = Field(default_factory=list, description="已知痛点，供环节 3 撰写方案使用")
    campaign_raw: dict[str, float] | None = Field(
        default=None,
        description="模拟投放原始数：impressions / clicks / leads / spend / revenue",
    )
