from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Pass
from app.schemas import PassOut

router = APIRouter(prefix="/api/passes", tags=["passes"])


@router.get("", response_model=list[PassOut])
def list_passes(db: Session = Depends(get_db)):
    passes = db.execute(
        select(Pass).where(Pass.is_active.is_(True)).order_by(Pass.sort_order)
    ).scalars().all()
    return passes
