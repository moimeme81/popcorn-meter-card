"""Set up the default odds, or track any Kalshi market."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import KalshiError, async_open_markets, parse_link
from .const import DOMAIN

LATEST = "latest"


def label(market: dict[str, Any]) -> str:
    """One line describing a market."""
    text = market.get("title") or market["ticker"]
    if outcome := market.get("yes_sub_title"):
        text = f"{text} | {outcome}"
    return f"{text} (closes {market['close_time'][:10]})"


class PopcornConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add Popcorn Meter."""

    VERSION = 1

    def __init__(self) -> None:
        self._series = ""
        self._markets: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            link = user_input.get("link", "").strip()
            if not link:
                if any(not e.data for e in self._async_current_entries()):
                    return self.async_abort(reason="already_configured")
                return self.async_create_entry(title="Impeach-o-Meter", data={})
            series, ticker = parse_link(link)
            if not series:
                errors["base"] = "bad_link"
            else:
                try:
                    markets = await async_open_markets(self.hass, series)
                except KalshiError:
                    errors["base"] = "cannot_connect"
                else:
                    self._series = series
                    self._markets = [
                        m for m in markets if m["ticker"].startswith(ticker)
                    ] or markets
                    if self._markets:
                        return await self.async_step_market()
                    errors["base"] = "no_markets"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Optional("link"): str}),
            errors=errors,
        )

    async def async_step_market(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            ticker = user_input["market"]
            market = next(
                (m for m in self._markets if m["ticker"] == ticker), self._markets[-1]
            )
            name = user_input.get("name", "").strip()
            if not name:
                name = market.get("title") or self._series
                if ticker != LATEST and (outcome := market.get("yes_sub_title")):
                    name = f"{name} ({outcome})"
            await self.async_set_unique_id(f"{self._series}:{ticker}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=name, data={"series": self._series, "market": ticker}
            )
        options = [SelectOptionDict(value=LATEST, label="Latest deadline (automatic)")]
        options += [
            SelectOptionDict(value=m["ticker"], label=label(m)) for m in self._markets
        ]
        return self.async_show_form(
            step_id="market",
            data_schema=vol.Schema(
                {
                    vol.Required("market", default=LATEST): SelectSelector(
                        SelectSelectorConfig(
                            options=options, mode=SelectSelectorMode.DROPDOWN
                        )
                    ),
                    vol.Optional("name"): str,
                }
            ),
        )
