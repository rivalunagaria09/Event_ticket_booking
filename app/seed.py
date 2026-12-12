"""Create demo data:  python -m app.seed
Creates an admin (admin@example.com / Admin@1234), a user (user@example.com / User@1234)
and a few upcoming events. Safe to run more than once. FOR DEVELOPMENT ONLY."""
from datetime import timedelta

from sqlalchemy import select

from app import clock
from app.database import Base, SessionLocal, engine
from app.models import ROLE_ADMIN, ROLE_USER, Event, User
from app.security import hash_password


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    now = clock.utc_now().replace(minute=0, second=0, microsecond=0)
    users = [("admin@example.com", "Demo Admin", "Admin@1234", ROLE_ADMIN),
             ("user@example.com", "Demo User", "User@1234", ROLE_USER)]
    events = [
        ("CON-001", "Rock Night Live", "City Arena", "concert", 5, 1500.0, 200),
        ("CNF-001", "AI Developers Summit", "Convention Centre", "conference", 12, 2500.0, 120),
        ("SPT-001", "City Football Derby", "National Stadium", "sports", 8, 800.0, 500),
        ("THR-001", "The Midnight Play", "Grand Theatre", "theatre", 20, 600.0, 80),
        ("CON-002", "Classical Evening", "Symphony Hall", "concert", 30, 1200.0, 3),
    ]
    with SessionLocal() as db:
        for email, name, pwd, role in users:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(email=email, full_name=name, password_hash=hash_password(pwd), role=role))
        for code, name, venue, cat, days, price, seats in events:
            if not db.scalar(select(Event).where(Event.event_code == code)):
                db.add(Event(event_code=code, name=name, venue=venue, category=cat,
                             date_time=now + timedelta(days=days), ticket_price=price,
                             available_seats=seats))
        db.commit()
    print("Seeded demo data.")


if __name__ == "__main__":
    seed()
