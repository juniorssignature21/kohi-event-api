from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import bookings, leaderboard, passes, payments, staff
from app.seed import seed_passes

settings = get_settings()

app = FastAPI(title="Flow! Demo Day 2026 — Experience Passes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(passes.router)
app.include_router(bookings.router)
app.include_router(payments.router)
app.include_router(staff.router)
app.include_router(leaderboard.router)



@app.get("/")
def home():
    return {"message": "Kohi Event API is running"}

@app.on_event("startup")
def on_startup() -> None:
    init_db()
    seed_passes()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "event_name": settings.event_name,
        "event_theme": settings.event_theme,
        "event_date_label": settings.event_date_label,
    }
