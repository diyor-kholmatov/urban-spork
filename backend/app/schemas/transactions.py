from datetime import datetime

from pydantic import BaseModel, Field


class ParsedTransaction(BaseModel):
    type: str
    amount: int
    currency: str
    category_code: str
    note: str | None = None
    occurred_at: datetime
    confidence: float = Field(ge=0, le=1)


class ParseInput(BaseModel):
    telegram_user_id: int
    text: str
    source: str = "text"


class TransactionOut(BaseModel):
    id: int
    type: str
    amount: int
    currency: str
    category: str
    note: str | None
    occurred_at: datetime
