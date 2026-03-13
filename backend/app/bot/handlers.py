from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import TransactionSource
from app.services.parser import parse_transaction_text
from app.services.transactions import get_or_create_user, save_raw_input, save_transaction
from app.services.voice import transcribe_ogg_bytes

from .telegram_client import TelegramClient

telegram_client = TelegramClient(settings.bot_token)


def _fmt_amount(amount: int) -> str:
    return f"{amount:,}".replace(",", " ")


def _confirmation_text(tx_type: str, amount: int, currency: str, category: str) -> str:
    type_label = "Expense" if tx_type == "expense" else "Income"
    return (
        f"✓ {type_label} saved\n\n"
        f"Amount: {_fmt_amount(amount)} {currency}\n"
        f"Category: {category}\n"
        "Date: Today"
    )


async def handle_update(update: dict, db: Session):
    message = update.get("message")
    if not message:
        return {"ok": True}

    from_user = message.get("from", {})
    chat = message.get("chat", {})

    telegram_user_id = from_user.get("id")
    chat_id = chat.get("id")
    if not telegram_user_id or not chat_id:
        return {"ok": True}

    user = get_or_create_user(db, telegram_user_id)

    text = message.get("text")
    source = TransactionSource.TEXT

    if not text and message.get("voice"):
        source = TransactionSource.VOICE
        file_id = message["voice"]["file_id"]
        file_path = await telegram_client.get_file_path(file_id)
        audio_bytes = await telegram_client.download_file(file_path)
        text = await transcribe_ogg_bytes(audio_bytes)
        if not text:
            await telegram_client.send_message(
                chat_id,
                "Voice transcription is not configured yet. Please send this transaction as text.",
            )
            return {"ok": True}

    if not text:
        await telegram_client.send_message(chat_id, "Send a text or voice transaction, for example: Taxi 40k")
        return {"ok": True}

    parsed = parse_transaction_text(text, default_currency=user.default_currency, timezone=user.timezone)
    raw_input = save_raw_input(db, user.id, source.value, message.get("text"), stt_text=text if source == TransactionSource.VOICE else None)

    if not parsed:
        await telegram_client.send_message(
            chat_id,
            "I couldn't parse this transaction. Try: 'Taxi 40k' or 'Salary 5 million'.",
        )
        return {"ok": True}

    tx = save_transaction(db, user.id, parsed, source=source, raw_input_id=raw_input.id)

    await telegram_client.send_message(chat_id, _confirmation_text(tx.type, tx.amount, tx.currency, tx.category))
    return {"ok": True}
