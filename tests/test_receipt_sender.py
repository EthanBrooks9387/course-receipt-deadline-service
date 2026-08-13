from datetime import date
from decimal import Decimal

from edtech_receipts.models import CourseOrder
from edtech_receipts.receipt_sender import send_course_receipt


class RecordingEmailClient:
    def __init__(self) -> None:
        self.payload: dict[str, str] = {}
        self.idempotency_key = ""

    def send(self, payload: dict[str, str], *, idempotency_key: str) -> dict[str, str]:
        self.payload = payload
        self.idempotency_key = idempotency_key
        return {"message_id": "msg_1042"}


def test_receipt_sets_course_deadline_and_reporting_label() -> None:
    client = RecordingEmailClient()
    order = CourseOrder(
        order_id="COURSE-1042",
        learner_name="Mina",
        learner_email="mina@example.com",
        course_title="Practical Python APIs",
        educator_name="Alex Rivera",
        purchased_on=date(2026, 8, 13),
        access_days=30,
        amount=Decimal("49.00"),
        currency="USD",
    )

    result = send_course_receipt(order, client)  # type: ignore[arg-type]

    assert result.course_deadline == date(2026, 9, 12)
    assert result.educator_report_label == "Practical Python APIs / cohort ending 2026-09-12"
    assert "Finish by <strong>2026-09-12</strong>" in client.payload["html"]
    assert client.idempotency_key == "course-receipt:COURSE-1042"

