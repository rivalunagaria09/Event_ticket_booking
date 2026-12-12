"""Booking and cancelling tickets (the core business rules live here)."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import clock
from app.errors import AppError, ConflictError, ForbiddenError, NotFoundError
from app.models import STATUS_CANCELLED, STATUS_CONFIRMED, Booking, Event, User
from app.services.event_service import get_event_or_404


def book_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    event = get_event_or_404(db, event_id)
    if event.date_time <= clock.utc_now():
        raise AppError("This event has already started and cannot be booked")
    if event.available_seats == 0:
        raise AppError("This event is sold out")

    # One atomic UPDATE: only succeeds if enough seats are still free. This stops two
    # people at the same moment from buying the same last seats (no overselling).
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.available_seats >= tickets)
        .values(available_seats=Event.available_seats - tickets)
    )
    if result.rowcount == 0:
        db.rollback()
        db.refresh(event)
        raise AppError(f"Only {event.available_seats} seat(s) available, you asked for {tickets}")

    booking = Booking(
        user_id=user.id, event_id=event.id, tickets=tickets,
        total_price=round(event.ticket_price * tickets, 2),  # price at the time of booking
        booked_at=clock.utc_now(), status=STATUS_CONFIRMED,
    )
    db.add(booking)
    db.commit()
    return booking


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise NotFoundError("Booking not found")
    if booking.user_id != user.id:
        raise ForbiddenError("You can only cancel your own bookings")
    if booking.status == STATUS_CANCELLED:
        raise ConflictError("This booking is already cancelled")
    if booking.event.date_time <= clock.utc_now():
        raise AppError("This event has already started, so the booking cannot be cancelled")

    booking.status = STATUS_CANCELLED
    db.execute(update(Event).where(Event.id == booking.event_id)
               .values(available_seats=Event.available_seats + booking.tickets))
    db.commit()
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    return list(db.scalars(
        select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())))


def can_cancel(booking: Booking) -> bool:
    return booking.status == STATUS_CONFIRMED and booking.event.date_time > clock.utc_now()
