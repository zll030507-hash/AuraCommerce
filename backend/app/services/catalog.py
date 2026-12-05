"""服务能力库与模板库的读取。

与 repository 一样，这里是感知「数据从哪来」的地方之一。
升级为真实数据库或 CMS 时，只需替换这个类。
"""

import json
import os
from pathlib import Path
from typing import Any

from app.services.repository import DEFAULT_DATA_DIR


class Catalog:
    def __init__(self, data_dir: Path | str | None = None) -> None:
        resolved = data_dir or os.getenv("AURA_DATA_DIR") or DEFAULT_DATA_DIR
        self.data_dir = Path(resolved)

    def _load(self, name: str) -> Any:
        return json.loads((self.data_dir / name).read_text(encoding="utf-8"))

    def capabilities(self) -> list[dict[str, Any]]:
        return self._load("capabilities.json")["modules"]

    def playbooks(self) -> dict[str, Any]:
        return self._load("playbooks.json")
