from datetime import timedelta
from decimal import Decimal
from html import escape

from .infrai_email import InfraiEmailClient
from .models import CourseOrder, ReceiptResult


def _money(amount: Decimal, currency: str) -> str:
    return f"{currency} {amount:.2f}"


def send_course_receipt(order: CourseOrder, client: InfraiEmailClient) -> ReceiptResult:
    deadline = order.purchased_on + timedelta(days=order.access_days)
    report_label = f"{order.course_title} / cohort ending {deadline.isoformat()}"
    html = (
        f"<h1>Receipt for {escape(order.course_title)}</h1>"
        f"<p>Hi {escape(order.learner_name)}, your course access is open.</p>"
        f"<p>Order <strong>{escape(order.order_id)}</strong>: "
        f"{escape(_money(order.amount, order.currency))}</p>"
        f"<p>Finish by <strong>{deadline.isoformat()}</strong>. "
        f"Your educator is {escape(order.educator_name)}.</p>"
    )
    data = client.send(
        {
            "to": str(order.learner_email),
            "subject": f"Receipt {order.order_id}: {order.course_title}",
            "html": html,
        },
        idempotency_key=f"course-receipt:{order.order_id}",
    )
    return ReceiptResult(
        message_id=str(data["message_id"]),
        order_id=order.order_id,
        course_deadline=deadline,
        educator_report_label=report_label,
    )

