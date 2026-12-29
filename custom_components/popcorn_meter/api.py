"""Read Kalshi's public market data."""

from datetime import datetime
import re
from typing import Any

from aiohttp import ClientError, ClientTimeout

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import API_HOSTS


class KalshiError(Exception):
    """Kalshi could not be read."""


async def async_open_markets(hass: HomeAssistant, series: str) -> list[dict[str, Any]]:
    """Return the open markets of a series, soonest deadline first."""
    session = async_get_clientsession(hass)
    error: Exception | None = None
    for host in API_HOSTS:
        try:
            async with session.get(
                f"{host}/trade-api/v2/markets",
                params={"series_ticker": series, "status": "open", "limit": "1000"},
                timeout=ClientTimeout(total=20),
            ) as response:
                response.raise_for_status()
                markets = (await response.json())["markets"]
            return sorted(markets, key=close_time)
        except (ClientError, TimeoutError, KeyError, TypeError, ValueError) as err:
            error = err
    raise KalshiError(f"{series}: {error!r}")


def close_time(market: dict[str, Any]) -> datetime:
    """Deadline of a market."""
    return datetime.fromisoformat(market["close_time"])


def price(market: dict[str, Any]) -> float:
    """Last traded price, 0 to 1."""
    try:
        return float(market["last_price_dollars"])
    except (KeyError, TypeError, ValueError):
        return 0.0


def has_outcomes(markets: list[dict[str, Any]]) -> bool:
    """Candidates or ranges share a deadline; a deadline ladder does not."""
    return len({m["close_time"] for m in markets}) < len(markets)


async def async_series_title(hass: HomeAssistant, series: str) -> str:
    """Readable name of a series, or its ticker."""
    session = async_get_clientsession(hass)
    for host in API_HOSTS:
        try:
            async with session.get(
                f"{host}/trade-api/v2/series/{series}",
                timeout=ClientTimeout(total=20),
            ) as response:
                response.raise_for_status()
                return (await response.json())["series"]["title"] or series
        except (ClientError, TimeoutError, KeyError, TypeError, ValueError):
            continue
    return series


def parse_link(text: str) -> tuple[str, str]:
    """Turn a Kalshi link or ticker into (series, ticker prefix)."""
    text = text.strip().split("?")[0].split("#")[0].rstrip("/")
    if "kalshi.com" in text:
        parts = text.split("/markets/")
        if len(parts) != 2:
            return "", ""
        segments = parts[1].split("/")
        series, last = segments[0].upper(), segments[-1].upper()
        ticker = last if last.startswith(series) else series
    else:
        ticker = text.upper()
        series = ticker.split("-")[0]
    if not re.fullmatch(r"[A-Z0-9]+", series):
        return "", ""
    return series, ticker
