"""JSON 数据层。

这是全项目**唯一**感知「数据从哪来」的地方。升级到真实数据库或 CRM 时，
只需替换这个类的实现，`domain/`、`routers/` 一行都不用改。
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from app.schemas.client import Client, Stage
from app.schemas.seed import ClientSeed

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[3] / "data"


class ClientRepository:
    def __init__(self, data_dir: Path | str | None = None) -> None:
        resolved = data_dir or os.getenv("AURA_DATA_DIR") or DEFAULT_DATA_DIR
        self.data_dir = Path(resolved)
        self.clients_dir = self.data_dir / "clients"

    def list_seeds(self) -> list[ClientSeed]:
        if not self.clients_dir.exists():
            return []
        seeds = [
            ClientSeed.model_validate(json.loads(path.read_text(encoding="utf-8")))
            for path in sorted(self.clients_dir.glob("*.json"))
        ]
        return seeds

    def get_seed(self, client_id: str) -> ClientSeed | None:
        path = self.clients_dir / f"{client_id}.json"
        if not path.exists():
            return None
        return ClientSeed.model_validate(json.loads(path.read_text(encoding="utf-8")))

    def build_client(self, seed: ClientSeed) -> Client:
        """seed -> Client。ICP 分数与各环节产出在后续里程碑中逐步填充。"""
        return Client(
            id=seed.id,
            company=seed.company,
            domain=seed.domain,
            industry=seed.industry,
            hq=seed.hq,
            one_liner=seed.one_liner,
            stage=Stage.discovered,
        )

    def list_clients(self) -> list[Client]:
        clients = [self.build_client(seed) for seed in self.list_seeds()]
        # ICP 分高者在前，未分析的排在最后
        return sorted(clients, key=lambda c: (-(c.icp.score if c.icp else -1), c.id))
