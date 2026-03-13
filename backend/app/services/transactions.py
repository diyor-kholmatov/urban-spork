from sqlalchemy.orm import Session

from app.db.models import Category, RawInput, Transaction, TransactionSource, TransactionStatus, TransactionType, User
from app.schemas.transactions import ParsedTransaction, TransactionOut


def get_or_create_user(db: Session, telegram_user_id: int) -> User:
    user = db.query(User).filter(User.telegram_user_id == telegram_user_id).first()
    if user:
        return user

    user = User(telegram_user_id=telegram_user_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def save_raw_input(db: Session, user_id: int, input_type: str, raw_text: str | None, stt_text: str | None = None) -> RawInput:
    raw_input = RawInput(user_id=user_id, input_type=input_type, raw_text=raw_text, stt_text=stt_text)
    db.add(raw_input)
    db.commit()
    db.refresh(raw_input)
    return raw_input


def find_category_id(db: Session, category_code: str) -> int:
    category = db.query(Category).filter(Category.code == category_code, Category.is_active == 1).first()
    if category:
        return category.id

    fallback = db.query(Category).filter(Category.code == "other_expense").first()
    if fallback:
        return fallback.id

    raise ValueError("Category seed not found")


def save_transaction(
    db: Session,
    user_id: int,
    parsed: ParsedTransaction,
    source: TransactionSource,
    raw_input_id: int | None,
) -> TransactionOut:
    tx = Transaction(
        user_id=user_id,
        type=TransactionType(parsed.type),
        amount_minor=parsed.amount,
        currency=parsed.currency,
        category_id=find_category_id(db, parsed.category_code),
        occurred_at=parsed.occurred_at,
        note=parsed.note,
        source=source,
        parse_confidence=int(parsed.confidence * 100),
        status=TransactionStatus.CONFIRMED if parsed.confidence >= 0.85 else TransactionStatus.DRAFT,
        raw_input_id=raw_input_id,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    category = db.query(Category).filter(Category.id == tx.category_id).first()

    return TransactionOut(
        id=tx.id,
        type=tx.type.value,
        amount=tx.amount_minor,
        currency=tx.currency,
        category=category.name_en if category else "Other",
        note=tx.note,
        occurred_at=tx.occurred_at,
    )
