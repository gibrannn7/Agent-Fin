from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_env: str = "development"
    debug: bool = True
    port: int = 8000
    
    groq_api_key: str = ""
    llama_cloud_api_key: str = ""
    
    supabase_url: str = ""
    supabase_service_role_key: str = ""
    connection_string: str = ""
    
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    
    brevo_api_key: str = ""
    brevo_sender_email: str = "noreply@fio-investor.ai"
    
    x_api_key: str = ""
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
