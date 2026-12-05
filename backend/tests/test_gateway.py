"""模型网关的降级契约。

这是 M5 最要紧的部分：模型是锦上添花。无论它因为什么原因不可用，
业务流程都必须照常跑完，只是文案回落到模板原文。

所以这里不测「模型多聪明」，只测「模型挂掉时我们有多稳」。
"""

import pytest

from app.core import llm_gateway as gw


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in (
        gw.API_KEY_ENV,
        gw.PANIC_ENV,
        gw.BASE_URL_ENV,
        gw.MODEL_ENV,
        gw.TIMEOUT_ENV,
    ):
        monkeypatch.delenv(key, raising=False)


def test_not_configured_returns_fallback():
    assert gw.is_available() is False
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason == "not_configured"


def test_panic_switch_disables_model(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")
    monkeypatch.setenv(gw.PANIC_ENV, "1")
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason == "panic_switch"


def test_successful_call_returns_text_and_tokens(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")
    monkeypatch.setenv(gw.MODEL_ENV, "a-test-model")
    prompts: list[dict] = []

    def fake_post(payload):
        prompts.append(payload)
        return {
            "choices": [{"message": {"content": "润色后的文案"}}],
            "usage": {"total_tokens": 120},
        }

    monkeypatch.setattr(gw, "_post", fake_post)
    result = gw.generate("系统", "用户")
    assert result.text == "润色后的文案"
    assert result.tokens == 120
    assert result.fallback_reason is None
    assert prompts[0]["model"] == "a-test-model"


def test_timeout_falls_back(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")

    def boom(payload):
        raise TimeoutError("too slow")

    monkeypatch.setattr(gw, "_post", boom)
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason == "timeout"


def test_http_error_falls_back(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")

    def boom(payload):
        raise RuntimeError("503 Service Unavailable")

    monkeypatch.setattr(gw, "_post", boom)
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason.startswith("error:")


def test_empty_response_falls_back(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")
    monkeypatch.setattr(
        gw,
        "_post",
        lambda payload: {"choices": [], "usage": {"total_tokens": 0}},
    )
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason == "empty_response"


def test_blank_text_counts_as_empty(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")
    monkeypatch.setattr(
        gw,
        "_post",
        lambda payload: {
            "choices": [{"message": {"content": "    "}}],
            "usage": {"total_tokens": 5},
        },
    )
    result = gw.generate("系统", "用户")
    assert result.text is None
    assert result.fallback_reason == "empty_response"


def test_unconfigured_never_calls_network(monkeypatch):
    calls = {"n": 0}

    def spy(payload):
        calls["n"] += 1
        return {}

    monkeypatch.setattr(gw, "_post", spy)
    gw.generate("系统", "用户")
    assert calls["n"] == 0


def test_panic_never_calls_network(monkeypatch):
    monkeypatch.setenv(gw.API_KEY_ENV, "sk-test")
    monkeypatch.setenv(gw.PANIC_ENV, "true")
    calls = {"n": 0}

    def spy(payload):
        calls["n"] += 1
        return {}

    monkeypatch.setattr(gw, "_post", spy)
    gw.generate("系统", "用户")
    assert calls["n"] == 0
