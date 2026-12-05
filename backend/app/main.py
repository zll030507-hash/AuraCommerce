from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import clients, stages
from app.schemas.client import DIMENSION_LABELS, STAGE_LABELS

app = FastAPI(
    title="AuraCommerce · AI 出海营销助手",
    description="发掘需要出海营销服务的 AI 企业，并串联分析 → 联系 → 方案 → 交付 → 复盘的业务闭环。",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clients.router)
app.include_router(stages.router)
app.include_router(stages.admin_router)


@app.get("/api/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.get("/api/meta")
def meta() -> dict:
    """前端所需的元信息，避免把中文标签硬编码在前端。"""
    return {
        "app": "AuraCommerce AI 出海营销助手",
        "version": "0.1.0",
        "mode": "script",  # script = 剧本模式（无需模型）；model = 已接入模型
        "stages": [
            {"key": key.value, "label": label} for key, label in STAGE_LABELS.items()
        ],
        "dimensions": [
            {"key": key.value, "label": label} for key, label in DIMENSION_LABELS.items()
        ],
        "stages_required": [
            "潜在客户分析",
            "潜在客户联系",
            "方案撰写",
            "执行交付",
            "数据复盘",
        ],
    }
