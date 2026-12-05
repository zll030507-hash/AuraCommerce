"""模型网关 —— 唯一与模型服务通信的地方。

设计前提：**模型是锦上添花，不是必需品。**

1. 不配置也完整可用：没有 key 时直接返回降级信息，业务照常跑完。
2. 任何失败都不中断流程：超时、4xx/5xx、空响应一律降级为模板。
3. 预算护栏：单次输出上限 800 tokens，成本可粗略计算用于预算控制。
4. 紧急开关 `AURA_LLM_PANIC=1`：现场出问题一键整体回落到模板，不用改代码。

它**不**负责：该不该发这条消息、该报多少钱、该选哪个服务模块 ——
这些是 domain/ 里确定性逻辑的职责，模型无权参与。
"""

import os
import time
from dataclasses import dataclass

import httpx

API_KEY_ENV = "AURA_LLM_API_KEY"
BASE_URL_ENV = "AURA_LLM_BASE_URL"
MODEL_ENV = "AURA_LLM_MODEL"
PANIC_ENV = "AURA_LLM_PANIC"
TIMEOUT_ENV = "AURA_LLM_TIMEOUT"

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TIMEOUT = 20.0
MAX_OUTPUT_TOKENS = 800

# 粗略单价，仅用于预算护栏与展示，不作为计费依据。
ESTIMATED_USD_PER_1K_TOKENS = 0.00015


@dataclass
class LLMResult:
    text: str | None = None
    tokens: int = 0
    cost_usd: float = 0.0
    fallback_reason: str | None = None
    latency_ms: int = 0


def panic_enabled() -> bool:
    return os.getenv(PANIC_ENV, "").strip().lower() in {"1", "true", "yes", "on"}


def is_available() -> bool:
    return bool(os.getenv(API_KEY_ENV)) and not panic_enabled()


def _post(payload: dict) -> dict:
    """实际网络调用。单独抽出来，测试里可以直接替换它而不碰真实网络。"""
    base = os.getenv(BASE_URL_ENV, DEFAULT_BASE_URL).rstrip("/")
    timeout = float(os.getenv(TIMEOUT_ENV, DEFAULT_TIMEOUT))
    headers = {
        "Authorization": f"Bearer {os.getenv(API_KEY_ENV)}",
        "Content-Type": "application/json",
    }
    with httpx.Client(timeout=timeout) as client:
        response = client.post(f"{base}/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        return response.json()


def generate(
    system: str,
    user: str,
    temperature: float = 0.4,
    max_tokens: int = MAX_OUTPUT_TOKENS,
) -> LLMResult:
    if not os.getenv(API_KEY_ENV):
        return LLMResult(fallback_reason="not_configured")
    if panic_enabled():
        return LLMResult(fallback_reason="panic_switch")

    payload = {
        "model": os.getenv(MODEL_ENV, DEFAULT_MODEL),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": min(max_tokens, MAX_OUTPUT_TOKENS),
    }

    started = time.perf_counter()
    try:
        data = _post(payload)
    except (TimeoutError, httpx.TimeoutException):
        return LLMResult(fallback_reason="timeout", latency_ms=_elapsed(started))
    except Exception as exc:
        return LLMResult(
            fallback_reason=f"error: {type(exc).__name__}: {exc}",
            latency_ms=_elapsed(started),
        )

    tokens = int((data.get("usage") or {}).get("total_tokens", 0) or 0)
    choices = data.get("choices") or []
    text = ""
    if choices:
        text = (choices[0].get("message") or {}).get("content") or ""

    if not text.strip():
        return LLMResult(
            tokens=tokens,
            fallback_reason="empty_response",
            latency_ms=_elapsed(started),
        )

    return LLMResult(
        text=text.strip(),
        tokens=tokens,
        cost_usd=round(tokens / 1000 * ESTIMATED_USD_PER_1K_TOKENS, 6),
        latency_ms=_elapsed(started),
    )


def _elapsed(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)
