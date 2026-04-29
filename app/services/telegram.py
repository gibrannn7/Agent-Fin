import httpx
from tenacity import retry, stop_after_attempt, wait_fixed
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class TelegramService:
    def __init__(self):
        self.token = settings.telegram_bot_token
        self.chat_id = settings.telegram_chat_id
        self.base_url = f"https://api.telegram.org/bot{self.token}/sendMessage"

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
    async def send_message(self, text: str):
        if not self.token or not self.chat_id:
            logger.warning("Telegram credentials not configured.")
            return

        payload = {
            "chat_id": self.chat_id,
            "text": text,
            # "parse_mode": "Markdown"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(self.base_url, json=payload)
            response.raise_for_status()


async def get_telegram_service() -> TelegramService:
    return TelegramService()