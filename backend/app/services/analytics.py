from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import Category, Transaction, TransactionType, User


def _month_range(dt: datetime) -> tuple[datetime, datetime]:
    start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1)
    else:
        end = start.replace(month=start.month + 1)
    return start, end


def get_month_overview(db: Session, telegram_user_id: int, dt: datetime | None = None):
    user = db.query(User).filter(User.telegram_user_id == telegram_user_id).first()
    if not user:
        return {"expense": 0, "income": 0, "net": 0}

    now = dt or datetime.utcnow()
    start, end = _month_range(now)

    expense = (
        db.query(func.coalesce(func.sum(Transaction.amount_minor), 0))
        .filter(
            Transaction.user_id == user.id,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .scalar()
    )

    income = (
        db.query(func.coalesce(func.sum(Transaction.amount_minor), 0))
        .filter(
            Transaction.user_id == user.id,
            Transaction.type == TransactionType.INCOME,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .scalar()
    )

    return {
        "expense": int(expense or 0),
        "income": int(income or 0),
        "net": int((income or 0) - (expense or 0)),
    }


def get_category_spend(db: Session, telegram_user_id: int, dt: datetime | None = None):
    user = db.query(User).filter(User.telegram_user_id == telegram_user_id).first()
    if not user:
        return []

    now = dt or datetime.utcnow()
    start, end = _month_range(now)

    rows = (
        db.query(Category.name_en, func.coalesce(func.sum(Transaction.amount_minor), 0))
        .join(Transaction, Transaction.category_id == Category.id)
        .filter(
            Transaction.user_id == user.id,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .group_by(Category.name_en)
        .order_by(func.sum(Transaction.amount_minor).desc())
        .all()
    )

    return [{"category": category, "amount": int(amount)} for category, amount in rows]
