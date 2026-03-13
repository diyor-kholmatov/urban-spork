from fastapi import Depends, FastAPI, Header, HTTPException
from sqlalchemy.orm import Session

from app.api.routes import router as api_router
from app.bot.handlers import handle_update
from app.config import settings
from app.db.base import Base
from app.db.session import engine, get_db, SessionLocal
from app.services.seed import seed_categories

app = FastAPI(title="Finance Telegram MVP")
app.include_router(api_router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_categories(db)


@app.post("/webhook/telegram/{secret}")
async def telegram_webhook(secret: str, update: dict, x_telegram_bot_api_secret_token: str | None = Header(default=None), db: Session = Depends(get_db)):
    if secret != settings.bot_webhook_secret:
        raise HTTPException(status_code=403, detail="Invalid secret")

    if x_telegram_bot_api_secret_token and x_telegram_bot_api_secret_token != settings.bot_webhook_secret:
        raise HTTPException(status_code=403, detail="Invalid header token")

    return await handle_update(update, db)
