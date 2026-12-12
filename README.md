# TicketNest - Event Ticket Booking System

A full-stack Event Ticket Booking System built for the Incubyte TDD kata.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite file database, JWT login (PyJWT + bcrypt)
- **Frontend:** React (Vite), Tailwind CSS, HTML5/CSS3
- **Tests:** pytest (47 tests, 92% coverage) - see [docs/test-report.txt](docs/test-report.txt)

## What it does

- Register / log in (JWT token). The first admin is chosen with the `ADMIN_EMAILS` setting.
- Everyone logged in can browse upcoming events, search/filter, book tickets and cancel their own bookings.
- Admins can add, update and delete events and add seats.
- Business rules (all tested): unique event code, whole-number ticket count within available seats, no booking of started events, booking record with the price at booking time, cancel only by the owner, only before the event starts, only once, and seats go back after cancelling.

## Project layout

```
app/            backend (routers -> services -> database models)
  routers/      thin HTTP layer
  services/     business rules (booking, events, auth)
tests/          pytest tests (one fresh database per test)
frontend/       React + Tailwind single page app
docs/           test report
prompts/        unedited AI chat exports
```

## Run it locally

### 1. Backend (from the project root)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # then edit SECRET_KEY / ADMIN_EMAILS
python -m app.seed              # optional demo data (admin + events)
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

Demo logins after seeding (development only): `admin@example.com / Admin@1234`, `user@example.com / User@1234`.

### 2. Frontend (new terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 (the dev server forwards `/api` calls to the backend on port 8000).

### 3. Run the tests

```powershell
python -m pytest --cov=app --cov-report=term-missing
```

## API summary

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | /api/auth/register | public | Create account |
| POST | /api/auth/login | public | Get JWT token |
| GET | /api/events | logged in | Upcoming events |
| GET | /api/events/search | logged in | Filter by `q`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | /api/events | admin | Add event |
| PUT | /api/events/{id} | admin | Update event (send only changed fields) |
| DELETE | /api/events/{id} | admin | Delete event (blocked while it has confirmed bookings) |
| POST | /api/events/{id}/book | logged in | Body `{ "tickets": 2 }` |
| POST | /api/events/{id}/add-seats | admin | Body `{ "seats": 50 }` |
| GET | /api/bookings/me | logged in | My bookings |
| POST | /api/bookings/{id}/cancel | owner | Cancel a booking |

## Design notes

- **No overselling:** seats are reduced with one atomic SQL `UPDATE ... WHERE available_seats >= n`.
- **Times** are stored and returned in UTC; the browser shows them in local time.
- **Security:** passwords hashed with bcrypt, same error for wrong email/password, admin role checked on the server (not just hidden in the UI).

## Screenshots

_TODO: add your screenshots here (login, events, booking, my bookings, admin)._

## Test report

See [docs/test-report.txt](docs/test-report.txt) (47 passed, 92% coverage).

## My AI Usage

_Edit this section so it is true for YOU before you submit._

- **Tools used:** Claude (Anthropic) for brainstorming edge cases, TDD commit steps and code reviews, and for generating the remaining backend, tests, and React/Tailwind frontend from the kata requirements.
- **How I used it:** TODO - describe in your own words what you asked for and what you reviewed or changed yourself.
- **Reflection:** TODO - write your honest reflection on how AI helped and what you learned.
- Unedited chat exports are in `prompts/`.
