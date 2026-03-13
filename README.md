# Finance Telegram MVP

A launch-ready MVP scaffold for an AI-powered Telegram personal finance assistant with:

- multilingual text parsing (RU/EN/UZ)
- voice-to-text pipeline (via OpenAI transcription API)
- transaction storage in PostgreSQL
- Telegram bot webhook flow
- Telegram Mini App dashboard (overview, category spend, recent transactions)

## Quick start with Docker (one command)

From project root:

```bash
cp .env.example .env
docker compose up --build
```

After startup:

- Backend API: `http://localhost:8000/api/health`
- Mini App: `http://localhost:5173/?telegram_user_id=12345`

Stop everything:

```bash
docker compose down
```

Reset database volume:

```bash
docker compose down -v
```

## 1) Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

- `BOT_TOKEN` from BotFather
- `BOT_WEBHOOK_SECRET` random string
- `DATABASE_URL` Postgres DSN
- optional: `OPENAI_API_KEY` for voice transcription

Run backend:

```bash
uvicorn app.main:app --reload --port 8000
```

## 2) Telegram webhook

Set webhook after backend is public (HTTPS):

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -d "url=<YOUR_PUBLIC_DOMAIN>/webhook/telegram/<BOT_WEBHOOK_SECRET>" \
  -d "secret_token=<BOT_WEBHOOK_SECRET>"
```

## 3) Mini App setup

```bash
cd ../miniapp
npm install
npm run dev
```

Optional env:

- `VITE_API_BASE=http://localhost:8000/api`

Open local dashboard:

- `http://localhost:5173/?telegram_user_id=<YOUR_TELEGRAM_ID>`

## 4) Test examples

Send to bot:

- `Taxi 40k`
- `Spent 12 dollars on lunch`
- `Я потратил 50 тысяч на такси`
- `Bugun 20000 so'm ovqatga ketdi`
- `Salary 5 million`

## 5) MVP notes

- Confidence >= 0.85 saves as confirmed.
- Lower confidence saves as draft internally; UX can be expanded with quick-confirm buttons.
- For 5k–20k users, this modular monolith is enough.
