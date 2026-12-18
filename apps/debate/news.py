import json
import logging
import math
from datetime import datetime, timezone as datetime_timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

from django.core.cache import cache
from django.utils import timezone

from .countries import get_countries


LOGGER = logging.getLogger(__name__)
GDELT_API_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
NEWS_CACHE_SECONDS = 15 * 60
NEWS_FAILURE_CACHE_SECONDS = 5 * 60
NEWS_RATE_LIMIT_CACHE_SECONDS = 15 * 60
NEWS_MAX_RATE_LIMIT_CACHE_SECONDS = 60 * 60
NEWS_STALE_CACHE_SECONDS = 24 * 60 * 60
NEWS_FAILURE_CACHE_KEY = "debate_news_unavailable"
MAX_RESPONSE_BYTES = 1_000_000
MAX_ARTICLES = 50

NEWS_TOPICS = {
    "all": {
        "label": "Todas las temáticas",
        "query": '"United Nations" OR diplomacy OR international OR global',
    },
    "international-relations": {
        "label": "Política y relaciones internacionales",
        "query": 'diplomacy OR "foreign policy" OR "international relations"',
    },
    "economy": {
        "label": "Economía mundial",
        "query": '"global economy" OR international trade OR inflation',
    },
    "science": {
        "label": "Ciencia y tecnología",
        "query": 'science OR technology OR research OR innovation',
    },
    "environment": {
        "label": "Medioambiente y cambio climático",
        "query": 'climate OR environment OR biodiversity OR emissions',
    },
    "education": {
        "label": "Educación y juventud",
        "query": 'youth OR education OR students OR "young people"',
    },
    "human-rights": {
        "label": "Derechos humanos",
        "query": '"human rights" OR equality OR refugees',
    },
    "organizations": {
        "label": "Organismos internacionales",
        "query": '"United Nations" OR "World Health Organization" OR "European Union"',
    },
    "culture": {
        "label": "Cultura y sociedad",
        "query": 'culture OR society OR arts OR heritage',
    },
    "security": {
        "label": "Conflictos y seguridad internacional",
        "query": 'conflict OR security OR peacekeeping OR ceasefire',
    },
}

_COUNTRY_CODES_BY_SOURCE_NAME = {}
for _country in get_countries():
    for _name in (_country["name"], _country["official_name"]):
        _COUNTRY_CODES_BY_SOURCE_NAME[_name.casefold()] = _country["code"]


class NewsUnavailable(Exception):
    pass


def _stale_news(cache_key):
    cached = cache.get(f"{cache_key}:stale")
    if cached is None:
        return None
    return {**cached, "is_stale": True}


def _cache_news_failure(error=None):
    timeout = NEWS_FAILURE_CACHE_SECONDS
    if isinstance(error, HTTPError) and error.code == 429:
        timeout = NEWS_RATE_LIMIT_CACHE_SECONDS
        headers = getattr(error, "headers", None)
        retry_after = headers.get("Retry-After") if headers else None
        if retry_after:
            try:
                retry_at = parsedate_to_datetime(retry_after)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=datetime_timezone.utc)
                retry_seconds = math.ceil(
                    (retry_at - datetime.now(datetime_timezone.utc)).total_seconds()
                )
            except (TypeError, ValueError, OverflowError):
                try:
                    retry_seconds = int(retry_after)
                except (TypeError, ValueError):
                    retry_seconds = timeout
            timeout = min(
                NEWS_MAX_RATE_LIMIT_CACHE_SECONDS,
                max(timeout, retry_seconds),
            )
    cache.set(NEWS_FAILURE_CACHE_KEY, True, timeout)


def _article_country_code(source_country):
    return _COUNTRY_CODES_BY_SOURCE_NAME.get(source_country.strip().casefold(), "")


def _parse_article(article):
    if not isinstance(article, dict):
        return None

    title = article.get("title")
    url = article.get("url")
    domain = article.get("domain")
    source_country = article.get("sourcecountry")
    published_at = article.get("seendate")
    if not all(isinstance(value, str) and value.strip() for value in (title, url, domain)):
        return None

    if len(url) > 2_048:
        return None
    try:
        parsed_url = urlparse(url.strip())
        hostname = parsed_url.hostname
        parsed_url.port
    except ValueError:
        return None
    if (
        parsed_url.scheme != "https"
        or not hostname
        or parsed_url.username
        or parsed_url.password
    ):
        return None
    try:
        domain = hostname.encode("idna").decode("ascii").lower()
    except UnicodeError:
        return None

    try:
        published = datetime.strptime(published_at, "%Y%m%dT%H%M%SZ").replace(
            tzinfo=datetime_timezone.utc
        )
    except (TypeError, ValueError):
        return None

    return {
        "title": title.strip()[:300],
        "url": url.strip(),
        "domain": domain[:150],
        "source_country": source_country.strip()[:100] if isinstance(source_country, str) else "",
        "source_country_code": _article_country_code(source_country)
        if isinstance(source_country, str)
        else "",
        "published_at": timezone.localtime(published),
    }


def fetch_news(topic="all"):
    if topic not in NEWS_TOPICS:
        raise ValueError("Unknown news topic.")

    cache_key = f"debate_news:{topic}"
    cached = cache.get(cache_key)
    if cached is not None:
        return {**cached, "is_stale": False}

    if cache.get(NEWS_FAILURE_CACHE_KEY):
        stale = _stale_news(cache_key)
        if stale is not None:
            return stale
        raise NewsUnavailable("GDELT is temporarily unavailable.")

    parameters = urlencode(
        {
            "query": NEWS_TOPICS[topic]["query"],
            "mode": "ArtList",
            "format": "json",
            "maxrecords": MAX_ARTICLES,
            "sort": "DateDesc",
            "timespan": "7d",
        }
    )
    request = Request(
        f"{GDELT_API_URL}?{parameters}",
        headers={"User-Agent": "FORAJ-Web/0.1-alpha"},
    )

    try:
        with urlopen(request, timeout=8) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
        if len(payload) > MAX_RESPONSE_BYTES:
            raise NewsUnavailable("GDELT returned an oversized response.")
        data = json.loads(payload)
        if not isinstance(data, dict):
            raise NewsUnavailable("GDELT returned an invalid response.")
        raw_articles = data.get("articles", [])
        if not isinstance(raw_articles, list):
            raise NewsUnavailable("GDELT returned an invalid article list.")
    except NewsUnavailable:
        LOGGER.warning("GDELT response could not be used.")
        _cache_news_failure()
        stale = _stale_news(cache_key)
        if stale is not None:
            return stale
        raise
    except HTTPError as error:
        LOGGER.warning("GDELT news request failed: HTTP %s", error.code)
        _cache_news_failure(error)
        stale = _stale_news(cache_key)
        if stale is not None:
            return stale
        raise NewsUnavailable("No se pudo consultar el servicio de noticias.") from error
    except (
        HTTPException,
        URLError,
        TimeoutError,
        UnicodeDecodeError,
        json.JSONDecodeError,
    ) as error:
        LOGGER.warning("GDELT news request failed: %s", error.__class__.__name__)
        _cache_news_failure()
        stale = _stale_news(cache_key)
        if stale is not None:
            return stale
        raise NewsUnavailable("No se pudo consultar el servicio de noticias.") from error

    articles = []
    seen_urls = set()
    for raw_article in raw_articles[:MAX_ARTICLES]:
        normalized = _parse_article(raw_article)
        if normalized and normalized["url"] not in seen_urls:
            seen_urls.add(normalized["url"])
            articles.append(normalized)
    articles.sort(key=lambda item: item["published_at"], reverse=True)

    result = {
        "articles": articles,
        "updated_at": timezone.localtime(),
        "topic": topic,
        "is_stale": False,
    }
    cache.delete(NEWS_FAILURE_CACHE_KEY)
    cache.set(cache_key, result, NEWS_CACHE_SECONDS)
    cache.set(f"{cache_key}:stale", result, NEWS_STALE_CACHE_SECONDS)
    return result
