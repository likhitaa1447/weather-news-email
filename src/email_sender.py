from datetime import datetime
from email.message import EmailMessage
from html import escape
import smtplib
import ssl
from zoneinfo import ZoneInfo

def _weather_rows(weather: dict) -> str:
    labels = [
        ("condition", "Condition", ""),
        ("temperature_c", "Temperature", " °C"),
        ("feels_like_c", "Feels like", " °C"),
        ("humidity_percent", "Humidity", " %"),
        ("wind_kmh", "Wind speed", " km/h"),
        ("precipitation_mm", "Precipitation", " mm"),
        ("rain_probability_percent", "Rain probability", " %"),
        ("observed_at", "Observation time", ""),
    ]
    rows = []
    for key, label, unit in labels:
        value = weather.get(key)
        if value is not None and value != "":
            rows.append(
                f"<tr><td>{escape(label)}</td><td>{escape(str(value))}{unit}</td></tr>"
            )
    return "\n".join(rows)

def _news_section(title: str, articles: list[dict]) -> str:
    if not articles:
        return f"<h2>{escape(title)}</h2><p>No articles returned by the news API.</p>"
    entries = []
    for index, article in enumerate(articles, 1):
        headline = escape(article.get("title", "Untitled article"))
        publisher = escape(article.get("publisher", "Unknown publisher"))
        published = escape(article.get("published_at", ""))
        url = article.get("url", "")
        link = (
            f'<a href="{escape(url, quote=True)}">Read original article</a>'
            if url.startswith(("https://", "http://")) else "Link unavailable"
        )
        description = escape(article.get("description", ""))
        entries.append(
            f"<li><strong>{headline}</strong><br>"
            f"<small>{publisher} · {published}</small><br>"
            f"{description}<br>{link}</li>"
        )
    return f"<h2>{escape(title)}</h2><ol>{''.join(entries)}</ol>"

def build_email(weather: dict, news: dict, timezone_name: str) -> tuple[str, str, str]:
    now = datetime.now(ZoneInfo(timezone_name))
    date_label = now.strftime("%A, %d %B %Y")
    subject = f"Daily Weather & News Report — {date_label}"
    location = escape(weather.get("location", "Weather report"))
    html = f"""<!doctype html>
<html><body style="font-family:Arial,sans-serif;color:#202124;line-height:1.55">
<div style="max-width:760px;margin:auto;padding:20px">
<h1>Daily Weather &amp; News Report</h1><p>{escape(date_label)}</p>
<hr><h2>Weather — {location}</h2>
<table cellpadding="8" cellspacing="0" style="border-collapse:collapse;width:100%">
{_weather_rows(weather)}
</table>
<p><small>Weather source: {escape(str(weather.get('source') or 'Groq'))}</small></p>
<hr>{_news_section("International News — Top 2", news.get("international", []))}
<hr>{_news_section("Indian News — Top 2", news.get("india", []))}
<hr><p style="color:#666;font-size:12px">Automatically generated report. Weather section contains factual readings only.</p>
</div></body></html>"""
    plain = (
        f"{subject}\n\nWeather: {weather}\n\n"
        f"International news: {news.get('international', [])}\n\n"
        f"Indian news: {news.get('india', [])}"
    )
    return subject, html, plain

def send_email(settings, subject: str, html_body: str, plain_body: str) -> None:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.sender_email
    message["To"] = settings.receiver_email
    message.set_content(plain_body)
    message.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(
        settings.smtp_host, settings.smtp_port, context=context, timeout=30
    ) as smtp:
        smtp.login(settings.sender_email, settings.email_app_password)
        smtp.send_message(message)
