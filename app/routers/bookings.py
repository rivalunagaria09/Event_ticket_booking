from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Booking, User
from app.schemas import BookingOut
from app.services import booking_service

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


def to_booking_out(booking: Booking) -> BookingOut:
    """Join booking + event info so the frontend needs only one request."""
    return BookingOut(
        id=booking.id, event_id=booking.event_id, event_name=booking.event.name,
        event_venue=booking.event.venue, event_date_time=booking.event.date_time,
        tickets=booking.tickets, total_price=booking.total_price, booked_at=booking.booked_at,
        status=booking.status, can_cancel=booking_service.can_cancel(booking),
    )


@router.get("/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [to_booking_out(b) for b in booking_service.list_user_bookings(db, user)]


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return to_booking_out(booking_service.cancel_booking(db, user, booking_id))
