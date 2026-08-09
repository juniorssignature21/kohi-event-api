from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field, field_validator


class PassOut(BaseModel):
    id: int
    code: str
    name: str
    tagline: str
    price: Decimal
    voucher_value: Decimal
    description: str
    includes: list[str]
    excludes: list[str]
    redemption_note: str
    capacity: int | None
    remaining: int | None
    is_active: bool

    model_config = {"from_attributes": True}


class BookingCreate(BaseModel):
    pass_id: int
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str = Field(min_length=5, max_length=30)
    occupation: str = Field(default="", max_length=150)
    wants_updates: bool = False
    referred_by_code: str | None = Field(default=None, max_length=10)

    @field_validator("full_name", "phone")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("This field cannot be blank.")
        return v

    @field_validator("referred_by_code")
    @classmethod
    def normalize_code(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip().upper()
        return v or None


class RedemptionOut(BaseModel):
    id: int
    vendor_name: str
    amount: Decimal
    balance_after: Decimal
    note: str
    created_at: datetime

    model_config = {"from_attributes": True}


class BookingOut(BaseModel):
    booking_ref: str
    qr_token: str
    full_name: str
    email: str
    phone: str
    occupation: str
    amount_due: Decimal
    wallet_initial: Decimal
    wallet_balance: Decimal
    payment_status: str
    status: str
    created_at: datetime
    pass_: PassOut = Field(serialization_alias="pass_info")
    redemptions: list[RedemptionOut] = []
    qr_image: str | None = None
    referred_by_code: str | None = None

    model_config = {"from_attributes": True, "populate_by_name": True}


class BookingCreateResponse(BaseModel):
    booking_ref: str
    qr_token: str
    payment_status: str
    payment_link: str | None = None


class PaymentVerifyRequest(BaseModel):
    booking_ref: str
    transaction_id: str
    status: str


class RedeemRequest(BaseModel):
    qr_token: str
    amount: Decimal = Field(gt=0)
    vendor_name: str = Field(min_length=2, max_length=150)
    note: str = Field(default="", max_length=255)


class StaffLoginRequest(BaseModel):
    password: str


class BookingSummary(BaseModel):
    booking_ref: str
    qr_token: str
    full_name: str
    email: str
    phone: str
    pass_name: str
    amount_due: Decimal
    wallet_balance: Decimal
    wallet_initial: Decimal
    payment_status: str
    status: str
    created_at: datetime
    referred_by_code: str | None = None


class LeaderboardEntry(BaseModel):
    code: str
    name: str
    referral_count: int
    revenue: Decimal
