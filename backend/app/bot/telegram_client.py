import httpx


class TelegramClient:
    def __init__(self, bot_token: str):
        self.base_url = f"https://api.telegram.org/bot{bot_token}"

    async def send_message(self, chat_id: int, text: str):
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                f"{self.base_url}/sendMessage",
                json={"chat_id": chat_id, "text": text},
            )

    async def get_file_path(self, file_id: str):
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(f"{self.base_url}/getFile", params={"file_id": file_id})
            response.raise_for_status()
            data = response.json()
            return data["result"]["file_path"]

    async def download_file(self, file_path: str) -> bytes:
        file_url = self.base_url.replace("/bot", "/file/bot") + f"/{file_path}"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(file_url)
            response.raise_for_status()
            return response.content
