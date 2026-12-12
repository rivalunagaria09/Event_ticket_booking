"""App entry point. Run with:  uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import config
from app.database import Base, engine
from app.errors import AppError
from app.routers import auth, bookings, events


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)  # create tables on first run
    yield


app = FastAPI(title="Event Ticket Booking API", version="1.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=config.cors_origins(),
                   allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail}, headers=headers)


app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
