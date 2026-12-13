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

User: 
<img width="1600" height="854" alt="WhatsApp Image 2026-12-13 at 6 45 31 PM (1)" src="https://github.com/user-attachments/assets/a5866640-d13e-4301-8a9c-75d63fc9552b" />


Admin:


## Test report

See [docs/test-report.txt](docs/test-report.txt) (47 passed, 92% coverage).

## My AI Usage

- **Tools used:** Claude (Anthropic) for brainstorming edge cases, structuring TDD commit steps, and generating the FastAPI backend, `pytest` test suites, and React/Tailwind frontend; Gemini (Antigravity) for reviewing the Git history, troubleshooting the local Vite/FastAPI setup, and finalizing documentation.
- **How I used it:** I used structured prompts—breaking the kata into incremental TDD steps rather than generating everything at once—to scaffold the FastAPI authentication, event management, search, and booking/cancellation logic, the `pytest` test suites (`test_auth.py`, `test_events.py`, `test_search.py`, `test_booking.py`, `test_cancel.py`), and the React + Vite + Tailwind components. Afterward, I manually ran the `pytest` suite and started both the FastAPI and Vite servers to test the full flow in the browser, reviewed the generated code against the kata requirements, and verified edge cases such as seat-count validation, JWT authentication, and API proxy configuration.
- **Reflection:** AI significantly accelerated boilerplate setup and helped surface edge cases—such as preventing overselling with an atomic SQL seat update, storing the price at booking time, blocking bookings or cancellations after an event starts, and rejecting invalid or expired JWT tokens. Treating AI output as a first draft rather than final code was essential; running the automated test suite and testing the live UI caught setup issues and made sure every business rule worked as intended while helping me learn how FastAPI, SQLAlchemy, JWT auth, and React integrate cleanly.
- Unedited chat exports are in `prompts/`.
