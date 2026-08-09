import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _short_id() -> str:
    return uuid.uuid4().hex[:8].upper()


class Pass(Base):
    __tablename__ = "passes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    tagline: Mapped[str] = mapped_column(String(255), default="")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    voucher_value: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    description: Mapped[str] = mapped_column(Text, default="")
    includes: Mapped[list] = mapped_column(JSON, default=list)
    excludes: Mapped[list] = mapped_column(JSON, default=list)
    redemption_note: Mapped[str] = mapped_column(Text, default="")
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sold_count: Mapped[int] = mapped_column(Integer, default=0)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="pass_")

    @property
    def remaining(self) -> int | None:
        if self.capacity is None:
            return None
        return max(0, self.capacity - self.sold_count)


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    booking_ref: Mapped[str] = mapped_column(String(20), unique=True, index=True, default=_short_id)
    qr_token: Mapped[str] = mapped_column(String(36), unique=True, index=True, default=lambda: str(uuid.uuid4()))

    pass_id: Mapped[int] = mapped_column(ForeignKey("flow2026.passes.id"))
    pass_: Mapped["Pass"] = relationship(back_populates="bookings")

    full_name: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(150), index=True)
    phone: Mapped[str] = mapped_column(String(30))
    occupation: Mapped[str] = mapped_column(String(150), default="")
    wants_updates: Mapped[bool] = mapped_column(Boolean, default=False)
    referred_by_code: Mapped[str | None] = mapped_column(String(10), nullable=True, default=None)

    amount_due: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    wallet_initial: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    wallet_balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

    payment_status: Mapped[str] = mapped_column(String(20), default="PENDING")
    # PENDING | FREE | PAID | FAILED
    payment_method: Mapped[str] = mapped_column(String(30), default="")
    payment_ref: Mapped[str] = mapped_column(String(255), default="")
    tx_ref: Mapped[str] = mapped_column(String(100), default="")

    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    # PENDING | CONFIRMED | CANCELLED
    email_sent: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    redemptions: Mapped[list["Redemption"]] = relationship(
        back_populates="booking", order_by="Redemption.created_at.desc()"
    )


class Redemption(Base):
    __tablename__ = "redemptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("flow2026.bookings.id"))
    booking: Mapped["Booking"] = relationship(back_populates="redemptions")

    vendor_name: Mapped[str] = mapped_column(String(150))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    balance_after: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    note: Mapped[str] = mapped_column(String(255), default="")

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
