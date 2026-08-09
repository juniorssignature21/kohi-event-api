import uuid

import requests

from app.config import get_settings
from app.models import Booking

settings = get_settings()

BASE_URL = "https://api.flutterwave.com/v3"


def initiate_payment(booking: Booking) -> tuple[str | None, str | None, str]:
    """Returns (payment_link, error_message, tx_ref)."""
    tx_ref = str(uuid.uuid4())
    headers = {
        "Authorization": f"Bearer {settings.flutterwave_secret_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "tx_ref": tx_ref,
        "amount": str(booking.amount_due),
        "currency": "NGN",
        "redirect_url": f"{settings.frontend_url.rstrip('/')}/booking/callback?booking_ref={booking.booking_ref}",
        "customer": {
            "email": booking.email,
            "name": booking.full_name,
            "phonenumber": booking.phone,
        },
        "customizations": {
            "title": f"{settings.event_name} — {booking.pass_.name}",
            "description": f"Booking {booking.booking_ref}",
        },
        "meta": {
            "booking_ref": booking.booking_ref,
        },
    }

    try:
        response = requests.post(f"{BASE_URL}/payments", json=payload, headers=headers, timeout=15)
        result = response.json()
    except requests.RequestException as exc:
        return None, str(exc), tx_ref

    if result.get("status") == "success":
        return result["data"]["link"], None, tx_ref

    return None, result.get("message", "Payment initiation failed."), tx_ref


def verify_transaction(transaction_id: str) -> dict | None:
    headers = {"Authorization": f"Bearer {settings.flutterwave_secret_key}"}
    try:
        response = requests.get(
            f"{BASE_URL}/transactions/{transaction_id}/verify", headers=headers, timeout=15
        )
        result = response.json()
    except requests.RequestException:
        return None

    if result.get("status") == "success":
        return result.get("data")
    return None
