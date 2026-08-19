"""Referral codes are owned by cantaball_project's Django `authapp_user` table
(public schema) — same physical Postgres database, so we can read/join it
directly instead of duplicating marketer records here."""

from sqlalchemy import text
from sqlalchemy.engine import Row
from sqlalchemy.orm import Session

from app.config import get_settings

settings = get_settings()


def find_marketer(db: Session, code: str) -> Row | None:
    return db.execute(
        text(
            """
            SELECT id, email, username, first_name, last_name, referral_code
            FROM public.authapp_user
            WHERE is_marketer = true AND upper(referral_code) = upper(:code)
            LIMIT 1
            """
        ),
        {"code": code},
    ).mappings().first()


def get_leaderboard(db: Session, limit: int = 50) -> list[Row]:
    schema = settings.db_schema
    return db.execute(
        text(
            f"""
            SELECT
                u.referral_code AS code,
                COALESCE(NULLIF(TRIM(COALESCE(u.first_name, '') || ' ' || COALESCE(u.last_name, '')), ''), u.username) AS name,
                COUNT(b.id) AS referral_count,
                COALESCE(SUM(b.amount_due), 0) AS revenue
            FROM public.authapp_user u
            LEFT JOIN "{schema}".bookings b
                ON upper(b.referred_by_code) = upper(u.referral_code)
                AND b.status = 'CONFIRMED'
            WHERE u.is_marketer = true AND u.referral_code IS NOT NULL
            GROUP BY u.referral_code, u.username, u.first_name, u.last_name
            ORDER BY referral_count DESC, revenue DESC
            LIMIT :limit
            """
        ),
        {"limit": limit},
    ).mappings().all()
