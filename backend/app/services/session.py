"""运行时状态。

各环节的产出存在进程内存里，重启即重置 —— Demo 阶段够用，也让「重置演示」变成
一个有意义的功能而不是妥协。升级为真实产品时，把这里换成数据库即可，接口层无需改动。
"""

import threading

from app.schemas.client import Client


class SessionStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._clients: dict[str, Client] = {}

    def get(self, client_id: str) -> Client | None:
        with self._lock:
            return self._clients.get(client_id)

    def put(self, client: Client) -> Client:
        with self._lock:
            self._clients[client.id] = client
        return client

    def reset(self, client_id: str | None = None) -> None:
        with self._lock:
            if client_id is None:
                self._clients.clear()
            else:
                self._clients.pop(client_id, None)


SESSIONS = SessionStore()
