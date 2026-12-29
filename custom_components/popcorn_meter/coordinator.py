"""Fetch the odds once a day."""

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import KalshiError, async_open_markets, price
from .const import DOMAIN, SERIES

_LOGGER = logging.getLogger(__name__)


class PopcornCoordinator(DataUpdateCoordinator[dict[str, int | None]]):
    """Odds (0-100) for each series."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(hours=24),
        )
        # candidate or range behind each value
        self.outcomes: dict[str, str | None] = {}
        self.within = entry.data.get("within", "")
        # key -> (series, market ticker, "latest" or "leader")
        if "names" in entry.data:
            series = entry.data["series"]
            self.tracked = {t: (series, t) for t in entry.data["names"]}
        elif entry.data:
            # added with 2.2 or older: a single market
            self.tracked = {"custom": (entry.data["series"], entry.data["market"])}
        else:
            self.tracked = {key: (series, "latest") for key, series in SERIES.items()}

    async def _fetch(self, key: str, series: str, ticker: str) -> int:
        """Return the odds of one market, or of the latest deadline."""
        try:
            markets = await async_open_markets(self.hass, series)
            if ticker == "leader":
                markets = sorted(
                    (m for m in markets if m["ticker"].startswith(self.within)),
                    key=price,
                )
            elif ticker != "latest":
                markets = [m for m in markets if m["ticker"] == ticker]
            value = round(float(markets[-1]["last_price_dollars"]) * 100)
            self.outcomes[key] = markets[-1].get("yes_sub_title")
            return value
        except (KalshiError, IndexError, KeyError, TypeError, ValueError) as err:
            raise UpdateFailed(f"{series}: {err!r}") from err

    async def _async_update_data(self) -> dict[str, int | None]:
        data: dict[str, int | None] = {}
        errors: list[str] = []
        for key, (series, ticker) in self.tracked.items():
            try:
                data[key] = await self._fetch(key, series, ticker)
            except UpdateFailed as err:
                data[key] = None
                errors.append(str(err))
        if len(errors) == len(self.tracked):
            raise UpdateFailed("; ".join(errors))
        if errors:
            _LOGGER.warning("Could not fetch %s", "; ".join(errors))
        return data
