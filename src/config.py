import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


def groq_model() -> str:
    return os.getenv("GROQ_MODEL", "").strip() or "openai/gpt-oss-120b"


@dataclass(frozen=True)
class Settings:
    weather_location: str = os.getenv(
        "WEATHER_LOCATION", "Coimbatore, Tamil Nadu, India"
    )
    timezone: str = os.getenv("TIMEZONE", "Asia/Kolkata")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = field(default_factory=groq_model)
    freenews_api_key: str = os.getenv("FREENEWS_API_KEY", "")
    sender_email: str = os.getenv("SENDER_EMAIL", "")
    receiver_email: str = os.getenv("RECEIVER_EMAIL", "")
    email_app_password: str = os.getenv("EMAIL_APP_PASSWORD", "")
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "465"))

    def validate(self) -> None:
        required = {
            "GROQ_API_KEY": self.groq_api_key,
            "FREENEWS_API_KEY": self.freenews_api_key,
            "SENDER_EMAIL": self.sender_email,
            "RECEIVER_EMAIL": self.receiver_email,
            "EMAIL_APP_PASSWORD": self.email_app_password,
        }
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            raise RuntimeError(
                "Missing required environment variables: " + ", ".join(missing)
            )
