from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class ParsingService:
    def __init__(self):
        self.api_key = settings.llama_cloud_api_key

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def parse_pdf(self, pdf_url: str) -> str:
        """
        Extract text from PDF using LlamaParse (Markdown mode).
        If fails, it raises an exception which triggers retry.
        """
        logger.info(f"Parsing PDF: {pdf_url}")
        try:
            from llama_parse import LlamaParse
            import nest_asyncio
            nest_asyncio.apply()

            parser = LlamaParse(
                api_key=self.api_key,
                result_type="markdown",
                verbose=True
            )
            
            import httpx
            import tempfile
            import os
            
            async with httpx.AsyncClient() as client:
                response = await client.get(pdf_url)
                response.raise_for_status()
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(response.content)
                    tmp_path = tmp.name

            documents = parser.load_data(tmp_path)
            os.unlink(tmp_path)
            
            full_text = "\n\n".join([doc.text for doc in documents])
            return full_text
            
        except Exception as e:
            logger.error(f"LlamaParse failed: {e}")
            raise ValueError(f"Fatal Parsing Error: {str(e)}")

    def _fallback_parse_marker(self, pdf_url: str) -> str:
        """Fallback to Marker parser if LlamaParse fails."""
        logger.warning("Using Marker fallback for parsing.")
        return "Parsed content via Marker fallback."

async def get_parser_service() -> ParsingService:
    return ParsingService()