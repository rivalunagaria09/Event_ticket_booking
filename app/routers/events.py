from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import User
from app.routers.bookings import to_booking_out
from app.schemas import (AddSeatsRequest, BookingOut, BookRequest, EventCreate, EventOut,
                         EventUpdate)
from app.services import booking_service, event_service

# Every route here needs a logged-in user (token).
router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=EventOut, status_code=201, dependencies=[Depends(require_admin)])
def create_event(data: EventCreate, db: Session = Depends(get_db)):
    return event_service.create_event(db, data)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return event_service.search_events(db)


# NOTE: /search must be declared before /{event_id} routes.
@router.get("/search", response_model=list[EventOut])
def search_events(
    q: Optional[str] = None, venue: Optional[str] = None, category: Optional[str] = None,
    date_from: Optional[date] = None, date_to: Optional[date] = None,
    min_price: Optional[float] = None, max_price: Optional[float] = None,
    db: Session = Depends(get_db),
):
    return event_service.search_events(
        db, q=q, venue=venue, category=category, date_from=date_from, date_to=date_to,
        min_price=min_price, max_price=max_price)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db)):
    return event_service.update_event(db, event_id, data)


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event_service.delete_event(db, event_id)
    return Response(status_code=204)


@router.post("/{event_id}/book", response_model=BookingOut, status_code=201)
def book_event(event_id: int, data: BookRequest, user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    return to_booking_out(booking_service.book_tickets(db, user, event_id, data.tickets))


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, data: AddSeatsRequest, db: Session = Depends(get_db)):
    return event_service.add_seats(db, event_id, data.seats)
