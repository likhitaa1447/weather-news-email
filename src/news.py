from datetime import datetime, timedelta, timezone
import requests

BASE_URL = "https://api.freenewsapi.io/v1"

def _published_time(article: dict) -> str:
    return str(article.get("published_at") or "")

def _normalize(article: dict) -> dict:
    return {
        "uuid": article.get("uuid"),
        "title": article.get("title") or "Untitled article",
        "publisher": article.get("publisher") or article.get("source") or "Unknown publisher",
        "published_at": _published_time(article),
        "url": (
            article.get("original_url")
            or article.get("url")
            or article.get("link")
            or ""
        ),
        "description": article.get("description") or article.get("summary") or "",
    }


def _article_url(api_key: str, article_uuid: str) -> str:
    response = requests.get(
        f"{BASE_URL}/details",
        headers={"x-api-key": api_key, "Accept": "application/json"},
        params={"uuid": article_uuid},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    article = payload.get("data")
    if not isinstance(article, dict):
        raise ValueError("FreeNewsAPI returned unexpected article details.")
    return str(article.get("original_url") or "")


def _request_news(api_key: str, params: dict) -> list[dict]:
    response = requests.get(
        f"{BASE_URL}/news",
        headers={"x-api-key": api_key, "Accept": "application/json"},
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    articles = payload.get("data", [])
    if not isinstance(articles, list):
        raise ValueError("FreeNewsAPI returned an unexpected data field.")
    return [_normalize(item) for item in articles if isinstance(item, dict)]

def fetch_top_news(api_key: str, count: int = 2) -> dict:
    """Return two newest India stories and two newest global stories.

    Global results exclude India so the international section is genuinely
    international rather than duplicating the Indian section.
    """
    if not api_key:
        raise ValueError("FREENEWS_API_KEY is not configured.")

    now = datetime.now(timezone.utc)
    params_common = {
        "language": "en",
        "order_by": "recent",
        "published_after": (now - timedelta(days=2)).isoformat(timespec="seconds"),
        "offset": 0,
    }
    india = _request_news(api_key, {**params_common, "country": "IN", "limit": 20})
    global_articles = _request_news(api_key, {**params_common, "limit": 50})

    # Avoid duplicate Indian stories in the international section.
    india_uuids = {
        article["uuid"] for article in india if article.get("uuid")
    }
    international = []
    for article in global_articles:
        url = article.get("url", "")
        if article.get("uuid") in india_uuids or (
            url and any(url == item.get("url") for item in india)
        ):
            continue
        international.append(article)

    # API order is recent-first; sort defensively by publication timestamp.
    def sort_key(item):
        try:
            return datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return datetime.min.replace(tzinfo=timezone.utc)

    india.sort(key=sort_key, reverse=True)
    international.sort(key=sort_key, reverse=True)
    selected = {
        "international": international[:count],
        "india": india[:count],
    }
    for articles in selected.values():
        for article in articles:
            if not article["url"] and article.get("uuid"):
                article["url"] = _article_url(api_key, article["uuid"])
    return selected
