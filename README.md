# Send course receipts with a real learning deadline

I built this small service around the moment an edtech order becomes useful: the learner needs a receipt and a date to finish, while the educator needs a stable label for reporting. Infrai handles delivery through one email endpoint and a single `INFRAI_API_KEY`; the course rules stay in ordinary Python.

The first version took me an evening to ship. I kept the service narrow because that is how I build side projects: one typed route, one visible decision, and one script I can run before wiring up checkout. There is no sender address in the payload, so the account's default sender is used.

## The order that moves through the service

`POST /orders/receipt` accepts an order with the learner, course, purchase date, access duration, amount, currency, and educator. For a purchase on `2026-08-13` with `access_days: 30`, the result contains a `2026-09-12` deadline, the delivery `message_id`, and the educator label `Practical Python APIs / cohort ending 2026-09-12`.

The receipt repeats that deadline in the email body. This keeps the learner-facing promise and the reporting value derived from the same decision instead of maintaining two dates.

## Run the shipping path

Create a virtual environment, install the package, and provide the key from your Infrai account:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
export INFRAI_API_KEY='your-key'
export RECEIPT_TO='you@example.com'
python scripts/send_sample_receipt.py
```

The successful script output includes the order ID, computed deadline, educator report label, and the `message_id` returned by `POST /v1/email/send`.

To run it as a backend route:

```bash
uvicorn edtech_receipts.service:app --reload
curl -X POST http://127.0.0.1:8000/orders/receipt \
  -H 'Content-Type: application/json' \
  -d '{"order_id":"COURSE-1042","learner_name":"Mina","learner_email":"mina@example.com","course_title":"Practical Python APIs","educator_name":"Alex Rivera","purchased_on":"2026-08-13","access_days":30,"amount":"49.00","currency":"USD"}'
```

## What I test before connecting checkout

The focused test fixes the purchase date and asserts the deadline, reporting label, email copy, and stable order-based idempotency key. A second request-boundary test confirms that a rate-limited send waits and retries with the same key.

```bash
pytest
```

That command is the exact local check. The HTTP client explicitly sends `POST`, decodes Infrai's `{ok, data, error, metadata}` envelope before judging the status, and surfaces rejected requests to the FastAPI route as client responses when appropriate. The retry path honors `Retry-After` and otherwise uses exponential backoff.

## Where I would extend it

This repository stops at receipt delivery and the reporting label returned to the caller. In my own backend, I would persist that result beside the order and let the educator dashboard group learners by `educator_report_label`; the email code would remain unchanged.

## License

MIT

## Production notes: Course Receipt Deadline Service

Quick start is above. For a real deployment you'll also need: The details below apply to Course Receipt Deadline Service.

**Account & key**

**Course Receipt Deadline Service:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Course Receipt Deadline Service: Email deliverability (required for real sending)**
- **Course Receipt Deadline Service:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Course Receipt Deadline Service:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Course Receipt Deadline Service:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
