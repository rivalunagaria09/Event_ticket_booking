"""Request / response shapes (validation happens here)."""
from datetime import datetime, timezone
from typing import Annotated, Optional

from pydantic import (AfterValidator, BaseModel, ConfigDict, Field, PlainSerializer,
                      StrictInt, StringConstraints)

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Email = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True,
                                         pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


def _to_naive_utc(value: datetime) -> datetime:
    """Accept aware or naive datetimes; store as naive UTC (naive = already UTC)."""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _to_iso_z(value: datetime) -> str:
    return value.replace(tzinfo=None).isoformat() + "Z"


UtcDateTime = Annotated[datetime, AfterValidator(_to_naive_utc), PlainSerializer(_to_iso_z, return_type=str, when_used="json")]


# ---------- auth ----------
class RegisterRequest(BaseModel):
    email: Email
    full_name: NonEmptyStr
    password: str = Field(min_length=8, max_length=72)  # bcrypt only reads 72 bytes


class LoginRequest(BaseModel):
    email: Email
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- events ----------
class EventCreate(BaseModel):
    event_code: NonEmptyStr
    name: NonEmptyStr
    venue: NonEmptyStr
    category: NonEmptyStr
    date_time: UtcDateTime
    ticket_price: float = Field(ge=0)
    available_seats: StrictInt = Field(ge=0)


class EventUpdate(BaseModel):
    """PUT body: send only the fields you want to change."""
    event_code: Optional[NonEmptyStr] = None
    name: Optional[NonEmptyStr] = None
    venue: Optional[NonEmptyStr] = None
    category: Optional[NonEmptyStr] = None
    date_time: Optional[UtcDateTime] = None
    ticket_price: Optional[float] = Field(default=None, ge=0)
    available_seats: Optional[StrictInt] = Field(default=None, ge=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: UtcDateTime
    ticket_price: float
    available_seats: int


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(ge=1)


# ---------- bookings ----------
class BookRequest(BaseModel):
    tickets: StrictInt = Field(ge=1)


class BookingOut(BaseModel):
    id: int
    event_id: int
    event_name: str
    event_venue: str
    event_date_time: UtcDateTime
    tickets: int
    total_price: float
    booked_at: UtcDateTime
    status: str
    can_cancel: bool
