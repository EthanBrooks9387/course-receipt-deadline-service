from datetime import date
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field


class CourseOrder(BaseModel):
    order_id: str = Field(min_length=1)
    learner_name: str = Field(min_length=1)
    learner_email: EmailStr
    course_title: str = Field(min_length=1)
    educator_name: str = Field(min_length=1)
    purchased_on: date
    access_days: int = Field(gt=0, le=730)
    amount: Decimal = Field(gt=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")


class ReceiptResult(BaseModel):
    message_id: str
    order_id: str
    course_deadline: date
    educator_report_label: str

