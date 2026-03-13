import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.schemas.transactions import ParsedTransaction

AMOUNT_RE = re.compile(r"(?P<num>\d+[\d\s.,]*)\s*(?P<suffix>k|m|mln|million|тыс|тысяч|млн)?", re.IGNORECASE)

CURRENCY_MAP = {
    "$": "USD",
    "usd": "USD",
    "dollar": "USD",
    "dollars": "USD",
    "доллар": "USD",
    "доллара": "USD",
    "uzs": "UZS",
    "som": "UZS",
    "so'm": "UZS",
    "soʻm": "UZS",
    "сум": "UZS",
    "сумов": "UZS",
}

EXPENSE_HINTS = ["spent", "potrat", "потрат", "ketdi", "buy", "купил", "taxi", "ovqat", "lunch"]
INCOME_HINTS = ["salary", "зарплат", "maosh", "income", "получил", "freelance", "bonus"]

CATEGORY_KEYWORDS = {
    "transport": ["taxi", "bus", "metro", "такси", "transport", "yo'l", "yol"],
    "food": ["food", "lunch", "dinner", "ovqat", "еда", "кафе"],
    "utilities": ["electricity", "internet", "коммун", "svet", "gaz"],
    "health": ["doctor", "apteka", "аптека", "hospital", "med"],
    "shopping": ["shop", "shopping", "market", "магазин", "kiyim"],
    "education": ["course", "kurs", "education", "учеб", "kitob"],
    "entertainment": ["cinema", "movie", "игр", "game", "concert"],
    "travel": ["trip", "avia", "hotel", "путеше", "safar"],
    "housing": ["rent", "ijara", "аренда", "home"],
    "salary": ["salary", "зарплат", "maosh"],
    "freelance": ["freelance", "project", "заказ"],
    "business": ["business", "biznes", "бизнес"],
    "gift": ["gift", "present", "подар", "sovg'a", "sovga"],
    "transfer": ["transfer", "perevod", "перевод", "o'tkazma", "otkazma"],
}


def _normalize_text(text: str) -> str:
    return " ".join(text.lower().strip().split())


def _parse_amount(normalized_text: str) -> int | None:
    match = AMOUNT_RE.search(normalized_text)
    if not match:
        return None

    raw_num = match.group("num").replace(" ", "").replace(",", "")
    try:
        amount = float(raw_num)
    except ValueError:
        return None

    suffix = (match.group("suffix") or "").lower()
    if suffix == "k" or suffix.startswith("тыс"):
        amount *= 1_000
    elif suffix in {"m", "mln", "million", "млн"}:
        amount *= 1_000_000

    return int(amount)


def _detect_currency(normalized_text: str, default_currency: str) -> str:
    for token, code in CURRENCY_MAP.items():
        if token in normalized_text:
            return code
    return default_currency


def _detect_type(normalized_text: str) -> str:
    for hint in INCOME_HINTS:
        if hint in normalized_text:
            return "income"
    for hint in EXPENSE_HINTS:
        if hint in normalized_text:
            return "expense"
    return "expense"


def _detect_category(normalized_text: str, tx_type: str) -> str:
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(word in normalized_text for word in keywords):
            if tx_type == "income" and category in {"salary", "freelance", "business", "gift", "transfer"}:
                return category
            if tx_type == "expense" and category not in {"salary", "freelance", "business", "gift", "transfer"}:
                return category
    return "other_income" if tx_type == "income" else "other_expense"


def _detect_datetime(normalized_text: str, timezone: str) -> datetime:
    now = datetime.now(ZoneInfo(timezone))
    if "yesterday" in normalized_text or "вчера" in normalized_text or "kecha" in normalized_text:
        return now - timedelta(days=1)
    return now


def parse_transaction_text(text: str, default_currency: str = "UZS", timezone: str = "Asia/Tashkent") -> ParsedTransaction | None:
    normalized_text = _normalize_text(text)
    amount = _parse_amount(normalized_text)
    if amount is None or amount <= 0:
        return None

    tx_type = _detect_type(normalized_text)
    category = _detect_category(normalized_text, tx_type)
    currency = _detect_currency(normalized_text, default_currency)
    occurred_at = _detect_datetime(normalized_text, timezone)

    confidence = 0.6
    if amount:
        confidence += 0.2
    if category not in {"other_expense", "other_income"}:
        confidence += 0.1
    if any(token in normalized_text for token in CURRENCY_MAP):
        confidence += 0.1

    return ParsedTransaction(
        type=tx_type,
        amount=amount,
        currency=currency,
        category_code=category,
        note=text[:120],
        occurred_at=occurred_at,
        confidence=min(1.0, confidence),
    )
