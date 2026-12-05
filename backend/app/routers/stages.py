"""五个业务环节的接口。

每个 POST 都返回**完整的 Client 对象**。前端整体替换，不做字段 diff。
按环节拆成独立接口，是为了让「某个环节还没接模型」时只影响它自己。
"""

from fastapi import APIRouter, HTTPException

from app.schemas.client import Client
from app.services.session import SESSIONS
from app.services.stages import ClientNotFound, StageNotReady, StageService

router = APIRouter(prefix="/api/clients", tags=["stages"])
admin_router = APIRouter(prefix="/api", tags=["admin"])


def get_service() -> StageService:
    return StageService()


def _run(method, client_id: str) -> Client:
    try:
        return method(client_id)
    except ClientNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except StageNotReady as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{client_id}/analysis", response_model=Client)
def run_analysis(client_id: str) -> Client:
    return _run(get_service().analysis, client_id)


@router.post("/{client_id}/outreach", response_model=Client)
def run_outreach(client_id: str) -> Client:
    return _run(get_service().outreach, client_id)


@router.post("/{client_id}/proposal", response_model=Client)
def run_proposal(client_id: str) -> Client:
    return _run(get_service().proposal, client_id)


@router.post("/{client_id}/delivery", response_model=Client)
def run_delivery(client_id: str) -> Client:
    return _run(get_service().delivery, client_id)


@router.post("/{client_id}/review", response_model=Client)
def run_review(client_id: str) -> Client:
    return _run(get_service().review, client_id)


@router.post("/{client_id}/run-all", response_model=Client)
def run_all(client_id: str) -> Client:
    """一键跑完 5 个环节，方便演示时不必逐个点击。"""
    service = get_service()
    result: Client | None = None
    for step in (
        service.analysis,
        service.outreach,
        service.proposal,
        service.delivery,
        service.review,
    ):
        result = _run(step, client_id)
    assert result is not None
    return result


@admin_router.post("/reset")
def reset() -> dict[str, bool]:
    """清空内存中的会话状态，回到初始剧本。"""
    SESSIONS.reset()
    return {"ok": True}
