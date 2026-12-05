"""文案润色层。

这一层是可选的：没有配置模型时，它原样返回模板文本，只附一句状态说明。
它的存在意义是把「模板已经写好的话术」调整得更贴合具体客户，
而不是让模型从零生成 —— 从零生成既不可控，也没必要。

硬性约束（写进 system prompt，也靠调用方验收）：
- 不新增任何事实、数字、客户名
- 不改变结构、语气与长度
- 金额一律不动（报价由 pricing.py 负责）
"""

from app.core import llm_gateway as gw

SYSTEM_PROMPT = """你是 AuraCommerce 的出海营销顾问，正在润色一封给 B2B 客户的英文或中文触达邮件。

规则：
1. 只做语言润色，让内容更贴合这家具体客户。
2. 绝不能新增原文没有的事实、数字、案例、客户名称或承诺。
3. 保持原文的段落结构和大致长度，不要扩写成营销长文。
4. 如果原文是中文，输出中文；如果是英文，输出英文。
5. 不要加标题、不要加解释，直接输出润色后的正文。"""


def polish_outreach(body: str, ctx: dict[str, str]) -> tuple[str, str]:
    """返回 (最终正文, 状态说明)。本函数永不抛异常。"""
    if not gw.is_available():
        return body, "未配置模型，使用模板原文"

    user = (
        f"客户：{ctx.get('company')}（{ctx.get('industry')}，{ctx.get('hq')}）\n"
        f"引用证据：{ctx.get('evidence')}\n"
        f"核心痛点：{ctx.get('pain')}\n\n"
        f"模板草稿：\n{body}"
    )

    try:
        result = gw.generate(SYSTEM_PROMPT, user)
    except Exception as exc:
        return body, f"润色异常（{type(exc).__name__}），使用模板原文"

    if result.text:
        return result.text, f"模型润色完成（{result.tokens} tokens，约 ${result.cost_usd:.4f}）"

    return body, f"模型不可用（{result.fallback_reason}），使用模板原文"
