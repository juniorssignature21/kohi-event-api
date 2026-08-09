from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Booking, Pass
from app.schemas import BookingCreate, BookingCreateResponse, BookingOut
from app.services.email import send_booking_confirmation
from app.services.flutterwave import initiate_payment
from app.services.marketers import find_marketer
from app.services.qr import qr_image_url, qr_png_bytes

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


def _get_booking_or_404(db: Session, qr_token: str) -> Booking:
    booking = db.execute(
        select(Booking)
        .options(joinedload(Booking.pass_), joinedload(Booking.redemptions))
        .where(Booking.qr_token == qr_token)
    ).unique().scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Pass not found.")
    return booking


@router.post("", response_model=BookingCreateResponse)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    pass_ = db.get(Pass, payload.pass_id)
    if not pass_ or not pass_.is_active:
        raise HTTPException(status_code=404, detail="Pass not found.")

    if pass_.remaining is not None and pass_.remaining <= 0:
        raise HTTPException(status_code=400, detail=f"{pass_.name} is sold out.")

    buyer_email = str(payload.email).lower()
    referred_by_code = None
    if payload.referred_by_code:
        marketer = find_marketer(db, payload.referred_by_code)
        if not marketer:
            raise HTTPException(status_code=400, detail="Invalid referral code.")
        if marketer["email"] and marketer["email"].lower() == buyer_email:
            raise HTTPException(status_code=400, detail="You cannot use your own referral code.")
        referred_by_code = marketer["referral_code"].upper()

    booking = Booking(
        pass_id=pass_.id,
        full_name=payload.full_name.strip(),
        email=buyer_email,
        phone=payload.phone.strip(),
        occupation=payload.occupation.strip(),
        wants_updates=payload.wants_updates,
        amount_due=pass_.price,
        wallet_initial=pass_.voucher_value,
        referred_by_code=referred_by_code,
    )

    is_free = pass_.price <= 0
    payment_link = None

    if is_free:
        booking.payment_status = "FREE"
        booking.status = "CONFIRMED"
        booking.wallet_balance = pass_.voucher_value
        pass_.sold_count += 1
        db.add(booking)
        db.commit()
        db.refresh(booking)
        booking.pass_ = pass_
        send_booking_confirmation(booking)
    else:
        booking.payment_status = "PENDING"
        booking.status = "PENDING"
        db.add(booking)
        db.commit()
        db.refresh(booking)
        booking.pass_ = pass_

        link, error, tx_ref = initiate_payment(booking)
        booking.tx_ref = tx_ref
        if not link:
            db.delete(booking)
            db.commit()
            raise HTTPException(status_code=502, detail=error or "Payment initiation failed.")
        db.commit()
        payment_link = link

    return BookingCreateResponse(
        booking_ref=booking.booking_ref,
        qr_token=booking.qr_token,
        payment_status=booking.payment_status,
        payment_link=payment_link,
    )


@router.get("/pass/{qr_token}", response_model=BookingOut)
def get_booking_by_token(qr_token: str, db: Session = Depends(get_db)):
    booking = _get_booking_or_404(db, qr_token)
    out = BookingOut.model_validate(booking)
    out.qr_image = qr_image_url(booking.qr_token)
    return out


@router.get("/pass/{qr_token}/qr.png")
def get_booking_qr_png(qr_token: str, db: Session = Depends(get_db)):
    _get_booking_or_404(db, qr_token)
    return Response(content=qr_png_bytes(qr_token), media_type="image/png")
