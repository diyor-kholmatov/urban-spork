import io

import httpx

from app.config import settings


async def transcribe_ogg_bytes(audio_data: bytes) -> str | None:
    if not settings.openai_api_key:
        return None

    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    files = {
        "file": ("voice.ogg", io.BytesIO(audio_data), "audio/ogg"),
        "model": (None, settings.stt_model),
    }

    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.post("https://api.openai.com/v1/audio/transcriptions", headers=headers, files=files)
        response.raise_for_status()
        data = response.json()
        return data.get("text")
