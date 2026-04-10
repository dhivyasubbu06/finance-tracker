"""Business logic for financial summaries and analytics."""

from datetime import datetime
from typing import Optional
from collections import defaultdict

from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.models.transaction import Transaction, TransactionType


def get_summary(db: Session, user_id: str):
    """Return overall financial summary for a user."""
    rows = db.query(Transaction).filter(Transaction.user_id == user_id).all()

    total_income = sum(t.amount for t in rows if t.type == TransactionType.INCOME)
    total_expenses = sum(t.amount for t in rows if t.type == TransactionType.EXPENSE)
    balance = round(total_income - total_expenses, 2)

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "balance": balance,
        "transaction_count": len(rows),
    }


def get_category_breakdown(db: Session, user_id: str, txn_type: Optional[TransactionType] = None):
    """Return spending/income grouped by category."""
    query = db.query(Transaction).filter(Transaction.user_id == user_id)
    if txn_type:
        query = query.filter(Transaction.type == txn_type)

    rows = query.all()
    breakdown: dict[str, float] = defaultdict(float)
    for t in rows:
        breakdown[t.category.value] += t.amount

    return {k: round(v, 2) for k, v in sorted(breakdown.items(), key=lambda x: -x[1])}


def get_monthly_totals(db: Session, user_id: str, year: Optional[int] = None):
    """Return monthly income and expense totals."""
    query = db.query(Transaction).filter(Transaction.user_id == user_id)
    if year:
        query = query.filter(extract("year", Transaction.date) == year)

    rows = query.all()
    months: dict[str, dict] = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
    for t in rows:
        key = t.date.strftime("%Y-%m")
        months[key][t.type.value] += t.amount

    return {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in sorted(months.items())}


def get_recent_activity(db: Session, user_id: str, limit: int = 10):
    """Return the most recent transactions."""
    return (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc())
        .limit(limit)
        .all()
    )
