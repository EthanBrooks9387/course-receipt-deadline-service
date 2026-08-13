import json

import httpx

from edtech_receipts.infrai_email import InfraiEmailClient


def test_send_retries_rate_limit_with_same_idempotency_key() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                429,
                headers={"Retry-After": "0"},
                json={"ok": False, "data": None, "error": {"code": "RATE_LIMITED"}, "metadata": {}},
            )
        return httpx.Response(
            200,
            json={"ok": True, "data": {"message_id": "msg_1042"}, "error": None, "metadata": {}},
        )

    client = InfraiEmailClient(
        "test-key",
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
    )
    result = client.send(
        {"to": "mina@example.com", "subject": "Receipt", "text": "Paid"},
        idempotency_key="course-receipt:COURSE-1042",
    )

    assert result["message_id"] == "msg_1042"
    assert len(requests) == 2
    assert {json.loads(request.content)["idempotency_key"] for request in requests} == {
        "course-receipt:COURSE-1042"
    }
