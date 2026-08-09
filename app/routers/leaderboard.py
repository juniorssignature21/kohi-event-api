from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import LeaderboardEntry
from app.services.marketers import get_leaderboard

router = APIRouter(prefix="/api/leaderboard", tags=["leaderboard"])


@router.get("", response_model=list[LeaderboardEntry])
def leaderboard(db: Session = Depends(get_db)):
    rows = get_leaderboard(db)
    return [LeaderboardEntry(**dict(row)) for row in rows]
