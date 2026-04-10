"""Analytics and summary routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, Role
from app.models.transaction import TransactionType
from app.schemas.transaction import TransactionResponse
from app.services.auth import get_current_user, require_role
from app.services.analytics import (
    get_summary,
    get_category_breakdown,
    get_monthly_totals,
    get_recent_activity,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary")
def summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Overall financial summary: total income, expenses, balance."""
    return get_summary(db, current_user.id)


@router.get("/category-breakdown")
def category_breakdown(
    txn_type: Optional[TransactionType] = Query(None, alias="type"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(Role.ANALYST, Role.ADMIN)),
):
    """Category-wise breakdown (Analyst / Admin)."""
    return get_category_breakdown(db, current_user.id, txn_type)


@router.get("/monthly")
def monthly(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(Role.ANALYST, Role.ADMIN)),
):
    """Monthly income/expense totals (Analyst / Admin)."""
    return get_monthly_totals(db, current_user.id, year)


@router.get("/recent", response_model=list[TransactionResponse])
def recent(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Most recent transactions."""
    return get_recent_activity(db, current_user.id, limit)
