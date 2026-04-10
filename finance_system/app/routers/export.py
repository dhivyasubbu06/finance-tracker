"""CSV / JSON export of transactions."""

import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.services.auth import get_current_user

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/csv")
def export_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download all transactions as CSV."""
    rows = db.query(Transaction).filter(Transaction.user_id == current_user.id).order_by(Transaction.date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "amount", "type", "category", "description", "date"])
    for t in rows:
        writer.writerow([t.id, t.amount, t.type.value, t.category.value, t.description or "", t.date.isoformat()])
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=transactions.csv"},
    )


@router.get("/json")
def export_json(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download all transactions as JSON."""
    rows = db.query(Transaction).filter(Transaction.user_id == current_user.id).order_by(Transaction.date.desc()).all()

    data = [
        {
            "id": t.id,
            "amount": t.amount,
            "type": t.type.value,
            "category": t.category.value,
            "description": t.description,
            "date": t.date.isoformat(),
        }
        for t in rows
    ]

    output = json.dumps(data, indent=2)
    return StreamingResponse(
        iter([output]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=transactions.json"},
    )
