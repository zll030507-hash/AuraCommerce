"""痛点 → 服务模块匹配 —— 纯函数。

方案撰写环节用它决定「客户说的痛，对应我们哪个服务模块」。

设计上刻意保持简单和确定：
- 只做关键词包含判断，不调用模型。同一个客户每次跑出来的模块顺序一致。
- 命中数相同时保留能力库原始顺序（依赖 Python sort 的稳定性），不引入随机性。
- 每个匹配结果都带回「解决了客户的哪条痛点」，这是方案可解释性的来源。
"""

from typing import Any


def match_modules(
    pains: list[str],
    capabilities: list[dict[str, Any]],
    limit: int = 4,
) -> list[dict[str, Any]]:
    """返回 [{"module": 模块定义, "matched_pains": [命中的痛点文本]}]，按命中数降序。"""
    if not pains:
        return []

    results: list[dict[str, Any]] = []

    for module in capabilities:
        keywords = [str(k).lower() for k in module.get("pain_keywords", [])]
        if not keywords:
            continue

        matched = [
            pain for pain in pains if any(keyword in pain.lower() for keyword in keywords)
        ]
        matched = list(dict.fromkeys(matched))

        if matched:
            results.append({"module": module, "matched_pains": matched})

    results.sort(key=lambda item: -len(item["matched_pains"]))
    return results[:limit] if limit > 0 else results
