import os
from datetime import date
from decimal import Decimal

from edtech_receipts.infrai_email import InfraiEmailClient
from edtech_receipts.models import CourseOrder
from edtech_receipts.receipt_sender import send_course_receipt


api_key = os.environ.get("INFRAI_API_KEY")
recipient = os.environ.get("RECEIPT_TO")
if not api_key or not recipient:
    raise SystemExit("Set INFRAI_API_KEY and RECEIPT_TO")

result = send_course_receipt(
    CourseOrder(
        order_id="COURSE-1042",
        learner_name="Mina",
        learner_email=recipient,
        course_title="Practical Python APIs",
        educator_name="Alex Rivera",
        purchased_on=date.today(),
        access_days=30,
        amount=Decimal("49.00"),
        currency="USD",
    ),
    InfraiEmailClient(api_key),
)
print(result.model_dump_json(indent=2))

