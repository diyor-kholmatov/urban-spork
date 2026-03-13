from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class TransactionSource(str, Enum):
    TEXT = "text"
    VOICE = "voice"


class TransactionStatus(str, Enum):
    CONFIRMED = "confirmed"
    DRAFT = "draft"
    CORRECTED = "corrected"


class CategoryKind(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    telegram_user_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    language_pref: Mapped[str] = mapped_column(String(8), default="en")
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Tashkent")
    default_currency: Mapped[str] = mapped_column(String(8), default="UZS")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kind: Mapped[CategoryKind] = mapped_column(SQLEnum(CategoryKind), index=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name_en: Mapped[str] = mapped_column(String(64))
    name_ru: Mapped[str] = mapped_column(String(64))
    name_uz: Mapped[str] = mapped_column(String(64))
    is_active: Mapped[int] = mapped_column(Integer, default=1)


class RawInput(Base):
    __tablename__ = "raw_inputs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    input_type: Mapped[str] = mapped_column(String(16))
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    stt_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    stt_meta_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    llm_output_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    type: Mapped[TransactionType] = mapped_column(SQLEnum(TransactionType), index=True)
    amount_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(8), default="UZS")
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[TransactionSource] = mapped_column(SQLEnum(TransactionSource))
    parse_confidence: Mapped[int] = mapped_column(Integer, default=100)
    status: Mapped[TransactionStatus] = mapped_column(SQLEnum(TransactionStatus), default=TransactionStatus.CONFIRMED)
    raw_input_id: Mapped[int | None] = mapped_column(ForeignKey("raw_inputs.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
