from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Booking
from app.schemas import BookingOut, PaymentVerifyRequest
from app.services.email import send_booking_confirmation
from app.services.flutterwave import verify_transaction
from app.services.qr import qr_image_url

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.post("/verify", response_model=BookingOut)
def verify_payment(payload: PaymentVerifyRequest, db: Session = Depends(get_db)):
    booking = db.execute(
        select(Booking)
        .options(joinedload(Booking.pass_), joinedload(Booking.redemptions))
        .where(Booking.booking_ref == payload.booking_ref)
    ).unique().scalar_one_or_none()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")

    if booking.payment_status == "PAID":
        out = BookingOut.model_validate(booking)
        out.qr_image = qr_image_url(booking.qr_token)
        return out

    if payload.status not in ("successful", "completed") or not payload.transaction_id:
        booking.payment_status = "FAILED"
        booking.status = "CANCELLED"
        db.commit()
        raise HTTPException(status_code=400, detail="Payment was not successful.")

    data = verify_transaction(payload.transaction_id)
    if (
        not data
        or data.get("status") != "successful"
        or data.get("tx_ref") != booking.tx_ref
        or Decimal(str(data.get("amount", 0))) < booking.amount_due
        or data.get("currency") != "NGN"
    ):
        booking.payment_status = "FAILED"
        booking.status = "CANCELLED"
        db.commit()
        raise HTTPException(status_code=400, detail="Payment verification failed.")

    booking.payment_status = "PAID"
    booking.status = "CONFIRMED"
    booking.payment_method = "Flutterwave"
    booking.payment_ref = str(payload.transaction_id)
    booking.wallet_balance = booking.wallet_initial
    booking.pass_.sold_count += 1
    db.commit()
    db.refresh(booking)

    send_booking_confirmation(booking)
    out = BookingOut.model_validate(booking)
    out.qr_image = qr_data_url(booking.qr_token)
    return out
