from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.database import get_db
from app.models import Booking, Redemption
from app.schemas import BookingOut, BookingSummary, RedeemRequest, StaffLoginRequest
from app.services.qr import qr_image_url

router = APIRouter(prefix="/api/staff", tags=["staff"])
settings = get_settings()


def require_staff(x_staff_key: str | None = Header(default=None)) -> None:
    if not x_staff_key or x_staff_key != settings.staff_password:
        raise HTTPException(status_code=401, detail="Invalid or missing staff key.")


@router.post("/login")
def staff_login(payload: StaffLoginRequest):
    if payload.password != settings.staff_password:
        raise HTTPException(status_code=401, detail="Incorrect password.")
    return {"ok": True, "staff_key": settings.staff_password}


@router.get("/bookings", response_model=list[BookingSummary], dependencies=[Depends(require_staff)])
def list_bookings(q: str = "", db: Session = Depends(get_db)):
    stmt = select(Booking).options(joinedload(Booking.pass_)).order_by(Booking.created_at.desc())
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                Booking.booking_ref.ilike(like),
                Booking.full_name.ilike(like),
                Booking.email.ilike(like),
                Booking.phone.ilike(like),
            )
        )
    bookings = db.execute(stmt.limit(200)).unique().scalars().all()
    return [
        BookingSummary(
            booking_ref=b.booking_ref,
            qr_token=b.qr_token,
            full_name=b.full_name,
            email=b.email,
            phone=b.phone,
            pass_name=b.pass_.name,
            amount_due=b.amount_due,
            wallet_balance=b.wallet_balance,
            wallet_initial=b.wallet_initial,
            payment_status=b.payment_status,
            status=b.status,
            created_at=b.created_at,
            referred_by_code=b.referred_by_code,
        )
        for b in bookings
    ]


@router.post("/redeem", response_model=BookingOut, dependencies=[Depends(require_staff)])
def redeem(payload: RedeemRequest, db: Session = Depends(get_db)):
    booking = db.execute(
        select(Booking)
        .options(joinedload(Booking.pass_), joinedload(Booking.redemptions))
        .where(Booking.qr_token == payload.qr_token)
    ).unique().scalar_one_or_none()

    if not booking:
        raise HTTPException(status_code=404, detail="Pass not found.")

    if booking.status != "CONFIRMED":
        raise HTTPException(status_code=400, detail="This pass is not confirmed yet.")

    if payload.amount > booking.wallet_balance:
        raise HTTPException(
            status_code=400,
            detail=f"Amount exceeds remaining balance of ₦{booking.wallet_balance:,.0f}.",
        )

    booking.wallet_balance -= payload.amount
    redemption = Redemption(
        booking_id=booking.id,
        vendor_name=payload.vendor_name.strip(),
        amount=payload.amount,
        balance_after=booking.wallet_balance,
        note=payload.note.strip(),
    )
    db.add(redemption)
    db.commit()
    db.refresh(booking)
    out = BookingOut.model_validate(booking)
    out.qr_image = qr_image_url(booking.qr_token)
    return out
