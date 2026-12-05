from fastapi import APIRouter, HTTPException

from app.schemas.client import Client
from app.services.stages import ClientNotFound, StageService

router = APIRouter(prefix="/api/clients", tags=["clients"])


def get_service() -> StageService:
    return StageService()


@router.get("", response_model=list[Client])
def list_clients() -> list[Client]:
    return get_service().list_all()


@router.get("/{client_id}", response_model=Client)
def get_client(client_id: str) -> Client:
    try:
        return get_service().get(client_id)
    except ClientNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
