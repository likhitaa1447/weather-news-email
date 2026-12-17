import logging
import sys
from pathlib import Path

if __package__:
    from .config import Settings
    from .weather import fetch_weather
    from .news import fetch_top_news
    from .email_sender import build_email, send_email
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from src.config import Settings
    from src.weather import fetch_weather
    from src.news import fetch_top_news
    from src.email_sender import build_email, send_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("weather-news-reporter")

def main() -> None:
    settings = Settings()
    settings.validate()

    logger.info("Fetching weather for %s", settings.weather_location)
    weather = fetch_weather(
    settings.groq_api_key,
    settings.weather_location,
    settings.groq_model)
    logger.info("Fetching international and Indian news")
    news = fetch_top_news(settings.freenews_api_key, count=2)

    if len(news["international"]) < 2:
        logger.warning("Only "
        "%d international articles were available",
                       len(news["international"]))
    if len(news["india"]) < 2:
        logger.warning("Only %d Indian articles were available", len(news["india"]))

    subject, html_body, plain_body = build_email(
        weather, news, settings.timezone
    )
    logger.info("Sending report to configured receiver")
    send_email(settings, subject, html_body, plain_body)
    logger.info("Report email sent successfully")

if __name__ == "__main__":
    main()
