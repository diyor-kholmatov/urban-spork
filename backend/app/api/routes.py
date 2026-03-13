from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Transaction, User
from app.db.session import get_db
from app.schemas.transactions import ParseInput
from app.services.analytics import get_category_spend, get_month_overview
from app.services.parser import parse_transaction_text
from app.services.transactions import get_or_create_user, save_raw_input, save_transaction

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/transactions/parse-and-save")
def parse_and_save(payload: ParseInput, db: Session = Depends(get_db)):
    user = get_or_create_user(db, payload.telegram_user_id)
    parsed = parse_transaction_text(payload.text, default_currency=user.default_currency, timezone=user.timezone)

    raw_input = save_raw_input(db, user.id, payload.source, payload.text)

    if not parsed:
        raise HTTPException(status_code=422, detail="Could not parse amount")

    tx = save_transaction(db, user.id, parsed, source=payload.source, raw_input_id=raw_input.id)
    return {"transaction": tx.model_dump(), "confidence": parsed.confidence}


@router.get("/dashboard/overview")
def dashboard_overview(telegram_user_id: int, db: Session = Depends(get_db)):
    return get_month_overview(db, telegram_user_id)


@router.get("/dashboard/categories")
def dashboard_categories(telegram_user_id: int, db: Session = Depends(get_db)):
    return get_category_spend(db, telegram_user_id)


@router.get("/transactions/recent")
def recent_transactions(telegram_user_id: int, limit: int = 20, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.telegram_user_id == telegram_user_id).first()
    if not user:
        return []

    rows = (
        db.query(Transaction)
        .filter(Transaction.user_id == user.id)
        .order_by(Transaction.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": row.id,
            "type": row.type.value,
            "amount": row.amount_minor,
            "currency": row.currency,
            "note": row.note,
            "occurred_at": row.occurred_at,
        }
        for row in rows
    ]
