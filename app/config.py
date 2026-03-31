import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.app_name = os.getenv("APP_NAME", "My Awesome App")
        self.debug = os.getenv("DEBUG", "False").lower() == "true"
        self.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./app.db")

        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.email_from = os.getenv("EMAIL_FROM", "")

        # Для Render — используем их домен
        self.app_url = os.getenv("APP_URL", "https://test-my-site-123.onrender.com")

        # Render дает PORT через переменную окружения
        self.port = int(os.getenv("PORT", "8000"))


@lru_cache()
def get_settings():
    return Settings()