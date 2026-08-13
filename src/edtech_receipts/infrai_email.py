import json
import time
from dataclasses import dataclass
from typing import Any, Callable

import httpx


@dataclass
class InfraiError(Exception):
    code: str
    detail: dict[str, Any]
    status_code: int

    def __str__(self) -> str:
        return f"{self.code}: {self.detail}"


class InfraiEmailClient:
    def __init__(
        self,
        api_key: str,
        *,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        max_attempts: int = 3,
    ) -> None:
        self._client = httpx.Client(
            base_url="https://api.infrai.cc",
            headers={"Authorization": f"Bearer {api_key}"},
            transport=transport,
            timeout=10.0,
        )
        self._sleep = sleep
        self._max_attempts = max_attempts

    def send(self, payload: dict[str, str], *, idempotency_key: str) -> dict[str, Any]:
        for attempt in range(self._max_attempts):
            response = self._client.request(
                method="POST",
                url="/v1/email/send",
                json={**payload, "idempotency_key": idempotency_key},
            )
            try:
                envelope = response.json()
            except json.JSONDecodeError:
                response.raise_for_status()
                raise RuntimeError("Infrai returned an unreadable response")

            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if response.status_code == 429 and attempt + 1 < self._max_attempts:
                    delay = float(response.headers.get("Retry-After", 2**attempt))
                    self._sleep(delay)
                    continue
                raise InfraiError(
                    code=str(error.get("code", "REQUEST_REJECTED")),
                    detail=error,
                    status_code=response.status_code,
                )

            response.raise_for_status()
            return dict(envelope.get("data") or {})

        raise RuntimeError("Retry attempts exhausted")
