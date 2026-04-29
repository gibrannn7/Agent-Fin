import httpx
from app.core.config import settings
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logger = logging.getLogger(__name__)

class BrevoService:
    def __init__(self):
        self.api_key = settings.brevo_api_key
        self.sender_email = settings.brevo_sender_email
        self.url = "https://api.brevo.com/v3/smtp/email"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def send_email(self, to_email: str, subject: str, content: str, is_verified: bool = True):
        if not self.api_key:
            logger.warning("Brevo API key not configured.")
            return

        headers = {
            "accept": "application/json",
            "api-key": self.api_key,
            "content-type": "application/json"
        }

        final_subject = subject if is_verified else f"[UNVERIFIED] {subject}"

        payload = {
            "sender": {"email": self.sender_email, "name": "FIO Investor"},
            "to": [{"email": to_email}],
            "subject": final_subject,
            "htmlContent": content
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(self.url, headers=headers, json=payload)
            response.raise_for_status()

async def get_brevo_service() -> BrevoService:
    return BrevoService()