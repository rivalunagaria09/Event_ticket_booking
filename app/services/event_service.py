"""Everything about events: create, read, search, update, delete, add seats."""
from datetime import date, datetime, time, timedelta
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import clock
from app.errors import AppError, ConflictError, NotFoundError
from app.models import STATUS_CANCELLED, STATUS_CONFIRMED, Booking, Event
from app.schemas import EventCreate, EventUpdate


def get_event_or_404(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    return event


def _ensure_code_free(db: Session, code: str, ignore_event_id: Optional[int] = None) -> None:
    existing = db.scalar(select(Event).where(Event.event_code == code))
    if existing is not None and existing.id != ignore_event_id:
        raise ConflictError(f"Event code '{code}' is already used by another event")


def create_event(db: Session, data: EventCreate) -> Event:
    _ensure_code_free(db, data.event_code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event_or_404(db, event_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if "event_code" in changes:
        _ensure_code_free(db, changes["event_code"], ignore_event_id=event.id)
    for field, value in changes.items():
        setattr(event, field, value)
    db.commit()
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event_or_404(db, event_id)
    has_confirmed = db.scalar(select(Booking.id).where(
        Booking.event_id == event.id, Booking.status == STATUS_CONFIRMED).limit(1))
    if has_confirmed is not None:
        raise ConflictError("This event has confirmed bookings. Cancel them before deleting the event")
    for booking in db.scalars(select(Booking).where(
            Booking.event_id == event.id, Booking.status == STATUS_CANCELLED)):
        db.delete(booking)
    db.delete(event)
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event_or_404(db, event_id)
    # Single SQL statement so two admins adding seats at once cannot lose an update.
    db.execute(update(Event).where(Event.id == event.id)
               .values(available_seats=Event.available_seats + seats))
    db.commit()
    db.refresh(event)
    return event


def search_events(
    db: Session, *, q: Optional[str] = None, venue: Optional[str] = None,
    category: Optional[str] = None, date_from: Optional[date] = None,
    date_to: Optional[date] = None, min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> list[Event]:
    """Upcoming events, optionally filtered. With no filters this is the plain event list."""
    if date_from and date_to and date_from > date_to:
        raise AppError("date_from must not be after date_to")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise AppError("min_price must not be greater than max_price")

    query = select(Event).where(Event.date_time > clock.utc_now())
    if q:
        query = query.where(Event.name.ilike(f"%{q.strip()}%"))
    if venue:
        query = query.where(Event.venue.ilike(f"%{venue.strip()}%"))
    if category:
        query = query.where(Event.category.ilike(category.strip()))
    if date_from:
        query = query.where(Event.date_time >= datetime.combine(date_from, time.min))
    if date_to:  # inclusive: up to the end of that day
        query = query.where(Event.date_time < datetime.combine(date_to + timedelta(days=1), time.min))
    if min_price is not None:
        query = query.where(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.where(Event.ticket_price <= max_price)
    return list(db.scalars(query.order_by(Event.date_time, Event.id)))
