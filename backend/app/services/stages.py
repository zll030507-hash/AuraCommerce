"""五个业务环节的编排。

每个环节的接口都返回**完整的 Client 对象**，前端整体替换而不做字段 diff ——
这是旧项目的经验：全量替换省掉「哪些字段变了」这一整类 bug。

每个环节只做三件事：
1. 读取当前状态（内存会话优先，退回到 seed 重新构建）
2. 用确定性逻辑 + 模板生成该环节产出
3. 推进阶段、保存、返回完整对象

所有环节都是**幂等**的：重复调用不会产生不同结果，也不会让阶段倒退。
"""

from app.domain.icp import evaluate
from app.domain.matching import match_modules
from app.domain.metrics import compute
from app.domain.planning import choose_outreach_playbook, choose_review_playbook
from app.domain.pricing import QuoteItem, quote
from app.domain.stage import promote
from app.schemas.client import (
    Client,
    Delivery,
    DeliverySample,
    DeliveryTask,
    FollowUpStep,
    IcpDimension,
    Outreach,
    OutreachMessage,
    Proposal,
    ProposalModule,
    Review,
    Stage,
)
from app.schemas.seed import ClientSeed
from app.services.catalog import Catalog
from app.services.enhance import polish_outreach
from app.services.repository import ClientRepository
from app.services.session import SESSIONS, SessionStore

# 未投放的客户在复盘环节使用的演示数据（来源：NovaMind 的模拟投放）
DEFAULT_CAMPAIGN: dict[str, float] = {
    "impressions": 48000,
    "clicks": 1150,
    "leads": 34,
    "spend": 3000,
    "revenue": 9000,
    "customers": 2,
}


class ClientNotFound(Exception):
    pass


class StageNotReady(Exception):
    """前置环节尚未完成。"""


def render(template: str, ctx: dict[str, str]) -> str:
    """填充模板占位符。

    刻意不用 str.format —— 话术里出现花括号或缺少某个 key 时不希望抛异常，
    营销文案的一个笔误不应该让整个接口 500。
    """
    result = template
    for key, value in ctx.items():
        result = result.replace("{" + key + "}", str(value))
    return result


class StageService:
    def __init__(
        self,
        repo: ClientRepository | None = None,
        catalog: Catalog | None = None,
        sessions: SessionStore | None = None,
    ) -> None:
        self.repo = repo or ClientRepository()
        self.catalog = catalog or Catalog()
        self.sessions = sessions or SESSIONS

    # ---------- 内部 ----------

    def _load(self, client_id: str) -> tuple[Client, ClientSeed]:
        seed = self.repo.get_seed(client_id)
        if seed is None:
            raise ClientNotFound(f"客户不存在: {client_id}")

        client = self.sessions.get(client_id) or self.repo.build_client(seed)
        return self._hydrate(client, seed), seed

    @staticmethod
    def _hydrate(client: Client, seed: ClientSeed) -> Client:
        """ICP 每次都由原始信号重算，保证改动权重后结果立刻一致。"""
        if seed.signals:
            client.icp = evaluate(seed.signals)
        return client

    def _commit(self, client: Client, stage: Stage) -> Client:
        client.stage = promote(client.stage, stage)
        return self.sessions.put(client)

    def _context(self, client: Client, seed: ClientSeed, playbook_key: str) -> dict[str, str]:
        signals = client.icp.signals if client.icp else []

        # 钩子信号：谈「可信度」时用产品力证据，其余用缺口证据
        dimension = (
            IcpDimension.product_maturity
            if playbook_key == "proof_first"
            else IcpDimension.marketing_gap
        )
        pool = [s for s in signals if s.dimension == dimension] or signals
        hook = max(pool, key=lambda s: s.target) if pool else None

        return {
            "company": client.company,
            "domain": client.domain,
            "industry": client.industry,
            "hq": client.hq,
            "evidence": hook.evidence if hook else "（暂无可引用的公开证据）",
            "pain": seed.pains[0] if seed.pains else "海外营销能力建设",
            "hook_note": f"引用信号 [{hook.code}]：{hook.label}" if hook else "无可用信号",
        }

    # ---------- 读取 ----------
    # 列表与详情必须和环节接口用同一套状态来源，否则前端会看到
    # 「环节跑完了但详情里还是空的」这种自相矛盾的画面。

    def get(self, client_id: str) -> Client:
        client, _ = self._load(client_id)
        return client

    def list_all(self) -> list[Client]:
        clients = [
            self._hydrate(self.sessions.get(seed.id) or self.repo.build_client(seed), seed)
            for seed in self.repo.list_seeds()
        ]
        return sorted(clients, key=lambda c: (-(c.icp.score if c.icp else -1), c.id))

    # ---------- 环节 1：潜在客户分析 ----------

    def analysis(self, client_id: str) -> Client:
        client, seed = self._load(client_id)
        if not seed.signals:
            raise StageNotReady("该客户没有任何可分析信号，无法评估")
        client.icp = evaluate(seed.signals)
        return self._commit(client, Stage.analyzed)

    # ---------- 环节 2：潜在客户联系 ----------

    def outreach(self, client_id: str) -> Client:
        client, seed = self._load(client_id)
        if client.icp is None:
            raise StageNotReady("请先完成「潜在客户分析」")

        library = self.catalog.playbooks()
        key = choose_outreach_playbook(client.icp.grade, client.icp.breakdown)
        playbook = library["outreach"][key]
        ctx = self._context(client, seed, key)

        email_tpl = playbook.get("email")
        linkedin_tpl = playbook.get("linkedin")

        if email_tpl and linkedin_tpl:
            subject_text = render(email_tpl["subject"], ctx)
            body_text, polish_note = polish_outreach(render(email_tpl["body"], ctx), ctx)
            primary = OutreachMessage(
                channel="email",
                subject=subject_text,
                body=body_text,
                hook=ctx["hook_note"],
            )
            short = OutreachMessage(
                channel="linkedin",
                subject=None,
                body=render(linkedin_tpl["body"], ctx),
                hook=ctx["hook_note"],
            )
        else:
            notice = "该客户按 nurture 策略处理，不生成销售话术。等出现新产品发布、融资或海外招聘等触发事件后再重新评估。"
            primary = OutreachMessage(channel="email", subject=None, body=notice, hook="策略为 nurture")
            short = OutreachMessage(channel="linkedin", subject=None, body=notice, hook="策略为 nurture")
            polish_note = "未调用模型（nurture 策略不生成话术）"

        client.outreach = Outreach(
            primary=primary,
            short=short,
            followups=[
                FollowUpStep(
                    day=item["day"],
                    channel=item["channel"],
                    body=render(item["template"], ctx),
                    goal=item["goal"],
                )
                for item in library["followups"]["standard"]
            ],
            basis_note=f"{playbook['verdict']}。{playbook['why']}（选用模板：{key}；文案{polish_note}）",
        )
        return self._commit(client, Stage.contacted)

    # ---------- 环节 3：方案撰写 ----------

    def proposal(self, client_id: str) -> Client:
        client, seed = self._load(client_id)
        if client.outreach is None:
            raise StageNotReady("请先完成「潜在客户联系」")

        matched = match_modules(seed.pains, self.catalog.capabilities(), limit=4)
        if not matched:
            raise StageNotReady("客户痛点无法匹配到任何服务模块，需要人工介入")

        modules = [
            ProposalModule(
                name=item["module"]["name"],
                pain="；".join(item["matched_pains"]),
                scope=item["module"]["scope"],
                duration_weeks=item["module"]["duration_weeks"],
            )
            for item in matched
        ]
        pricing = quote(
            [
                QuoteItem(
                    label=item["module"]["name"],
                    qty=1,
                    unit_price=float(item["module"]["unit_price"]),
                )
                for item in matched
            ]
        )
        weeks = max(module.duration_weeks for module in modules)

        client.proposal = Proposal(
            title=f"{client.company} 出海营销服务方案",
            summary=(
                f"针对 {len(seed.pains)} 条具体痛点，匹配 {len(modules)} 个服务模块，"
                f"并行执行约 {weeks} 周，报价 {pricing.currency} {pricing.total:,.0f}。"
                f"模块选择依据为客户痛点与能力库关键词的直接匹配，未使用模型推测。"
            ),
            modules=modules,
            pricing=pricing,
            timeline_weeks=weeks,
        )
        return self._commit(client, Stage.proposed)

    # ---------- 环节 4：执行交付 ----------

    _TASK_TEMPLATES = [
        ("准备", "梳理所需素材与访谈客户", "素材清单 + 访谈记录", "素材齐备且客户书面确认"),
        ("执行", "完成初稿并内部评审", "初稿", "内部评审通过，无事实性错误"),
        ("验收", "定稿并交付客户", "最终交付物", "客户书面确认接收"),
    ]

    _OWNERS = {"准备": "客户成功", "执行": "出海内容组", "验收": "客户成功"}

    def delivery(self, client_id: str) -> Client:
        client, seed = self._load(client_id)
        if client.proposal is None:
            raise StageNotReady("请先完成「方案撰写」")

        tasks: list[DeliveryTask] = []
        day = 1
        counter = 1

        for module in client.proposal.modules:
            span = max(module.duration_weeks * 7, 3)
            offset = span // len(self._TASK_TEMPLATES)

            for i, (phase, action, deliverable, acceptance) in enumerate(self._TASK_TEMPLATES):
                due = day + i * offset
                tasks.append(
                    DeliveryTask(
                        id=f"T{counter:02d}",
                        phase=f"{module.name} · {phase}",
                        title=f"{action}（{module.name}）",
                        owner=self._OWNERS[phase],
                        deliverable=deliverable,
                        acceptance=acceptance,
                        due_day=due,
                    )
                )
                counter += 1
            day += span

        client.delivery = Delivery(tasks=tasks, samples=self._samples(client, seed))
        return self._commit(client, Stage.delivered)

    def _samples(self, client: Client, seed: ClientSeed) -> list[DeliverySample]:
        """两份可直接查看的交付样例 —— 比纯文字描述有说服力得多。"""
        pain = seed.pains[0] if seed.pains else "海外获客成本偏高"

        landing = f"""# {client.company}

## Cut first-response time from hours to seconds

{client.company} helps teams automate customer conversations without losing the human touch that keeps buyers coming back.

### Why teams choose {client.company}

- **Deploy in days, not quarters.** Pre-built connectors for the channels your customers already use.
- **Speaks your customer's language.** Tone matched to your brand, not translated from Chinese.
- **Escalates before it hurts.** Complex cases route to a human with the full context attached.

### What changes in the first 90 days

| Before | After |
| --- | --- |
| Hours to first response | Seconds |
| Most tickets escalated | Only the genuinely hard ones |
| Three tools to reconcile | One dashboard |

> "We stopped losing weekend sales." — Head of CX, mid-market retail

**Start a 14-day pilot.** No card required.

---
*样例交付物，用于演示结构。所有数字为示意，实际项目须以客户真实数据替换。*

### 本页对应的客户痛点
{pain}
"""

        calendar = "\n".join(
            [
                "week,topic,format,primary_keyword,target_persona",
                "1,Why AI support fails at scale,blog,ai customer support,Head of CX",
                "1,The real cost of a slow first reply,linkedin,response time benchmark,Support Ops Lead",
                "2,A 14-day pilot checklist,landing page,ai support pilot,VP Operations",
                "2,What buyers actually ask on G2,g2 review,ai customer service software,Procurement",
                "3,Case study: cutting escalation rate,case study,escalation rate,Head of CX",
                "4,Monthly benchmark report,report,ai support benchmark,Analyst",
            ]
        )

        return [
            DeliverySample(title="英文落地页文案（样例）", kind="markdown", content=landing),
            DeliverySample(title="30 天内容日历（样例）", kind="csv", content=calendar),
        ]

    # ---------- 环节 5：数据复盘 ----------

    def review(self, client_id: str) -> Client:
        client, seed = self._load(client_id)
        if client.delivery is None:
            raise StageNotReady("请先完成「执行交付」")

        using_demo = not seed.campaign_raw
        raw = seed.campaign_raw or DEFAULT_CAMPAIGN
        metrics = compute(raw)

        library = self.catalog.playbooks()
        thresholds = library["thresholds"]
        key = choose_review_playbook(metrics, thresholds)
        playbook = library["review"][key]

        headline = (
            f"曝光 {metrics.impressions:,}，点击 {metrics.clicks:,}（CTR {metrics.ctr * 100:.2f}%），"
            f"留资 {metrics.leads}（{metrics.lead_rate * 100:.2f}%），"
            f"CPL ${metrics.cpl:.2f}，CAC ${metrics.cac:.2f}，ROAS {metrics.roas:.2f}"
        )

        findings = [
            ("（演示数据）" if using_demo else "") + headline,
            playbook["verdict"],
            playbook["steps"][0]["text"],
        ]

        client.review = Review(
            raw=raw,
            metrics=metrics,
            findings=findings,
            next_actions=[playbook["steps"][1]["text"], playbook["steps"][2]["text"]],
        )
        return self._commit(client, Stage.reviewed)
