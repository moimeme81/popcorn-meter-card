"""Fetch the odds once a day."""

from datetime import datetime, timedelta
import logging

from aiohttp import ClientError, ClientTimeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API_HOSTS, DOMAIN, SERIES

_LOGGER = logging.getLogger(__name__)


class PopcornCoordinator(DataUpdateCoordinator[dict[str, int | None]]):
    """Odds (0-100) for each series."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(hours=24),
        )

    async def _fetch(self, series: str) -> int:
        """Return the odds of the longest-range open market in a series."""
        session = async_get_clientsession(self.hass)
        error: Exception | None = None
        for host in API_HOSTS:
            try:
                async with session.get(
                    f"{host}/trade-api/v2/markets",
                    params={"series_ticker": series, "status": "open", "limit": "100"},
                    timeout=ClientTimeout(total=20),
                ) as response:
                    response.raise_for_status()
                    markets = (await response.json())["markets"]
                market = max(markets, key=lambda m: datetime.fromisoformat(m["close_time"]))
                return round(float(market["last_price_dollars"]) * 100)
            except (ClientError, TimeoutError, KeyError, TypeError, ValueError) as err:
                error = err
        raise UpdateFailed(f"{series}: {error!r}")

    async def _async_update_data(self) -> dict[str, int | None]:
        data: dict[str, int | None] = {}
        errors: list[str] = []
        for key, series in SERIES.items():
            try:
                data[key] = await self._fetch(series)
            except UpdateFailed as err:
                data[key] = None
                errors.append(str(err))
        if len(errors) == len(SERIES):
            raise UpdateFailed("; ".join(errors))
        if errors:
            _LOGGER.warning("Could not fetch %s", "; ".join(errors))
        return data
