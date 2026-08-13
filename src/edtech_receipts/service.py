import os

from fastapi import FastAPI, HTTPException

from .infrai_email import InfraiEmailClient, InfraiError
from .models import CourseOrder, ReceiptResult
from .receipt_sender import send_course_receipt

app = FastAPI(title="Course receipt service")


@app.post("/orders/receipt", response_model=ReceiptResult)
def create_receipt(order: CourseOrder) -> ReceiptResult:
    api_key = os.environ.get("INFRAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="INFRAI_API_KEY is required")

    try:
        return send_course_receipt(order, InfraiEmailClient(api_key))
    except InfraiError as exc:
        caller_status = exc.status_code if 400 <= exc.status_code < 500 else 502
        raise HTTPException(
            status_code=caller_status,
            detail={"code": exc.code, "message": exc.detail.get("message", "Request rejected")},
        ) from exc

